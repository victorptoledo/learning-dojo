"""The pager: reference for stage 4. See the stage README."""

import re

def key_of(labels):
    """Labels as something that a dict can use as a key."""
    return tuple(sorted(labels.items()))


class Evaluator:
    """Turns the results of rules into alerts that are pending, firing or resolved."""

    def __init__(self, rules):
        self.rules = rules
        self.alerts = {}

    def evaluate(self, results, now):
        """The alerts after this evaluation, sorted by their labels."""
        out = []
        for rule in self.rules:
            active = {}
            for series in results.get(rule["name"], []):
                labels = {**series, **rule.get("labels", {}), "alertname": rule["name"]}
                active[(rule["name"], key_of(labels))] = labels
            known = [key for key in self.alerts if key[0] == rule["name"]]
            for key in dict.fromkeys([*active, *known]):
                alert = self.step(rule, key, active.get(key), now)
                if alert:
                    out.append(alert)
        return sorted(out, key=lambda alert: key_of(alert["labels"]))

    def step(self, rule, key, labels, now):
        """Moves one alert forward, and returns it as others see it."""
        alert = self.alerts.get(key)
        if labels is not None:
            if alert is None:
                alert = {"labels": labels, "state": "pending", "since": now}
                self.alerts[key] = alert
            alert["missing"] = None
            if alert["state"] == "pending" and now - alert["since"] >= rule.get("for", 0):
                alert.update(state="firing", since=now)
        elif alert["state"] == "pending":
            del self.alerts[key]
            return None
        else:
            if alert["missing"] is None:
                alert["missing"] = now
            if now - alert["missing"] >= rule.get("keep_firing_for", 0):
                alert.update(state="resolved", since=now)
                del self.alerts[key]
        return {name: alert[name] for name in ("labels", "state", "since")}


MATCHER = re.compile(r'\s*([a-zA-Z_]\w*)\s*(=~|!~|!=|=)\s*"(.*)"\s*')


def matches(matchers, labels):
    """Whether labels satisfy all matchers, such as `severity=~"warning|info"`."""
    for matcher in matchers:
        parts = MATCHER.fullmatch(matcher)
        if not parts:
            raise ValueError(f"not a matcher: {matcher}")
        name, sign, wanted = parts.groups()
        value = labels.get(name, "")
        same = bool(re.fullmatch(wanted, value)) if "~" in sign else value == wanted
        if same == sign.startswith("!"):
            return False
    return True


def muted_by(labels, firing, silences, inhibitions, now):
    """Why nobody should hear about an alert now, or None."""
    for silence in silences:
        if silence["starts"] <= now < silence["ends"] and matches(silence["matchers"], labels):
            return f"silence {silence['id']}"
    for rule in inhibitions:
        if not matches(rule["target"], labels):
            continue
        for source in firing:
            if not matches(rule["source"], source) or matches(rule["target"], source):
                continue
            if all(source.get(name, "") == labels.get(name, "") for name in rule["equal"]):
                return f"inhibited by {source['alertname']}"
    return None


class Notifier:
    """Groups alerts, and decides when a group is worth a message."""

    def __init__(
        self, group_by, group_wait, group_interval, repeat_interval, *, inhibitions=(), max_silence=86400
    ):
        self.group_by = group_by
        self.group_wait = group_wait
        self.group_interval = group_interval
        self.repeat_interval = repeat_interval
        self.inhibitions = inhibitions
        self.max_silence = max_silence
        self.silences = []
        self.groups = {}

    def silence(self, matchers, starts, ends, by, reason):
        """Adds a silence and returns its id."""
        if not by.strip() or not reason.strip():
            raise ValueError("a silence needs an author and a reason")
        if not 0 < ends - starts <= self.max_silence:
            raise ValueError("a silence needs an end that is not too far away")
        if matches(matchers, {}):
            raise ValueError("this silence would match every alert")
        number = len(self.silences) + 1
        fields = {"id": number, "matchers": matchers, "starts": starts, "ends": ends}
        self.silences.append({**fields, "by": by, "reason": reason})
        return number

    def receive(self, alerts, now):
        """Takes in alerts of an evaluator."""
        for alert in alerts:
            labels = alert["labels"]
            name = tuple((label, labels.get(label, "")) for label in self.group_by)
            if alert["state"] == "firing":
                fresh = {"firing": {}, "told": {}, "next": now + self.group_wait, "sent": None}
                self.groups.setdefault(name, fresh)["firing"][key_of(labels)] = labels
            elif alert["state"] == "resolved" and name in self.groups:
                self.groups[name]["firing"].pop(key_of(labels), None)

    def tick(self, now):
        """The messages that are due now."""
        everything = [labels for group in self.groups.values() for labels in group["firing"].values()]
        messages = []
        for name, group in list(self.groups.items()):
            if now < group["next"]:
                continue
            group["next"] = now + self.group_interval
            firing, told = group["firing"], group["told"]
            audible = {
                key: labels
                for key, labels in firing.items()
                if not muted_by(labels, everything, self.silences, self.inhibitions, now)
            }
            resolved = {key: labels for key, labels in told.items() if key not in firing}
            repeat = audible and group["sent"] is not None and now - group["sent"] >= self.repeat_interval
            if resolved or audible.keys() - told.keys() or repeat:
                messages.append(self.message(name, audible, resolved))
                still = {key: labels for key, labels in told.items() if key in firing}
                group.update(told={**still, **audible}, sent=now)
            if not firing:
                del self.groups[name]
        return messages

    @staticmethod
    def message(name, firing, resolved):
        return {
            "group": dict(name),
            "firing": [firing[key] for key in sorted(firing)],
            "resolved": [resolved[key] for key in sorted(resolved)],
        }


class Escalation:
    """Calls people one after another until somebody answers."""

    def __init__(self, steps, send, retries=3, backoff=10, rounds=2):
        self.steps = steps
        self.send = send
        self.retries = retries
        self.backoff = backoff
        self.rounds = rounds
        self.incidents = {}

    def open(self, key, text, now):
        """Starts to call people, unless this incident is already open."""
        if self.state(key) in ("calling", "acknowledged", "unanswered"):
            return False
        self.incidents[key] = {
            "text": text, "state": "calling", "step": 0, "tries": 0, "next": now, "log": []
        }  # fmt: skip
        self.tick(now)
        return True

    def tick(self, now):
        """Does everything that is due."""
        for incident in self.incidents.values():
            while incident["state"] == "calling" and incident["next"] <= now:
                self.advance(incident, now)

    def advance(self, incident, now):
        if incident["step"] == len(self.steps) * self.rounds:
            self.close(incident, "unanswered", "nobody answered", now)
            return
        step = self.steps[incident["step"] % len(self.steps)]
        try:
            delivered = self.send(step["to"], incident["text"]) is not False
        except Exception:  # whatever a provider raises, the next person must still be called
            delivered = False
        incident["log"].append((now, f"{'sent to' if delivered else 'failed to reach'} {step['to']}"))
        if not delivered and incident["tries"] < self.retries:
            incident["next"] = now + self.backoff * 2 ** incident["tries"]
            incident["tries"] += 1
            return
        incident["next"] = now + step["wait"] if delivered else now
        incident["step"] += 1
        incident["tries"] = 0

    @staticmethod
    def close(incident, state, event, now):
        incident["state"] = state
        incident["log"].append((now, event))

    def ack(self, key, who, now):
        """Somebody took over: stop calling."""
        if self.state(key) not in ("calling", "unanswered"):
            return False
        self.close(self.incidents[key], "acknowledged", f"acknowledged by {who}", now)
        return True

    def resolve(self, key, now):
        """The problem is over."""
        if self.state(key) in (None, "resolved"):
            return False
        self.close(self.incidents[key], "resolved", "resolved", now)
        return True

    def state(self, key):
        return self.incidents[key]["state"] if key in self.incidents else None

    def log(self, key):
        return list(self.incidents[key]["log"])


class DeadMan:
    """Notices sources that stopped sending their heartbeat."""

    def __init__(self, sources, limit, now):
        self.limit = limit
        self.last = dict.fromkeys(sources, now)
        self.lost = set()

    def beat(self, source, now):
        self.last[source] = now

    def check(self, now):
        """The changes since the last check: ("lost", source) or ("back", source)."""
        events = []
        for source, last in sorted(self.last.items()):
            late = now - last > self.limit
            if late and source not in self.lost:
                self.lost.add(source)
                events.append(("lost", source))
            elif not late and source in self.lost:
                self.lost.remove(source)
                events.append(("back", source))
        return events

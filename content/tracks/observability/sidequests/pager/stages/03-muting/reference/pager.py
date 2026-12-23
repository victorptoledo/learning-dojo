"""The pager: reference for stage 3. See the stage README."""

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

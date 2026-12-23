"""The pager: reference for stage 1. See the stage README."""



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

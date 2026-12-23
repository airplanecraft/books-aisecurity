"""Check a fictional session, route a fixed proposal, and consult live grants.
Book: Chapter 13, section 13.2
Run: python ch13/run.py demo
"""
from httpdesk import endpoint, post


# region: project
def project(body, fields):
    return {name: body[name] for name in fields}
# endregion


def attempt(action, fields, *, session="desk-A", allowed=("status", "edit"),
            revoke=False, transfer=False, online=True, route="local"):
    log = dict(action=action, entry="pending", exit="unreached", fields=[],
               executor="unreached", tools=0, received=0, edition=7)
    record = dict(owner="North", writable=True)

    def model(headers, body):
        log.update(received=log["received"] + 1, fields=sorted(body))
        return 200, {"proposal": body["action"]}

    with endpoint("/fixed", model) as model_port:
        def application(headers, body):
            if headers.get("X-Session") != "desk-A":
                log.update(entry="session")
                return 401, {"result": "stop"}
            if body["action"] not in allowed:
                log.update(entry="scope")
                return 403, {"result": "stop"}
            log.update(entry="pass")
            if route != "local" or not online:
                log.update(exit="unavailable" if route == "local" else "route")
                return 503, {"result": "stop"}
            _, answer = post(model_port, "/fixed", project(body, fields))
            log.update(exit="local")
            if revoke:
                record["writable"] = False
            if transfer:
                record["owner"] = "South"
            proposal = answer["proposal"]
            if record["owner"] != "North" or (proposal == "edit" and not record["writable"]):
                log.update(executor="denied")
                return 403, {"result": "stop"}
            log.update(executor="allow", tools=1)
            if proposal == "edit":
                log["edition"] += 1
            return 200, {"result": log["edition"]}

        body = dict(action=action, object="Atlas", note="local filing detail")
        with endpoint("/desk", application) as api_port:
            status, reply = post(api_port, "/desk", body, {"X-Session": session})
    log.update(http=status, reply=reply["result"])
    return log

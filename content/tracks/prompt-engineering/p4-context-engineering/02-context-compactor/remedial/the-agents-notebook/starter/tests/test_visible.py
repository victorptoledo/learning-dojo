from notebook import Notebook


def test_a_plan():
    notebook = Notebook()
    assert notebook.run({"action": "write", "name": "plan", "text": "Buy milk\nCall Bob"}) == "saved plan (17 characters)"
    assert notebook.run({"action": "read", "name": "plan"}) == "1: Buy milk\n2: Call Bob"
    assert notebook.run({"action": "read", "name": "todo"}) == "error: no note todo. There are: plan"

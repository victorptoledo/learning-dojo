from tiny import render


def test_bold_and_a_script():
    assert render("**hi** <script>") == "<p><strong>hi</strong> &lt;script&gt;</p>"

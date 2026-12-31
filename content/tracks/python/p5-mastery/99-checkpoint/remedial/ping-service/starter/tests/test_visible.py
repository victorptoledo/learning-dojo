from ping import load_settings


def test_loads_the_settings():
    settings = load_settings({"API_TOKEN": "s3cret", "HOME": "/root"})
    assert settings.api_token.get_secret_value() == "s3cret"
    assert settings.log_level == "INFO"

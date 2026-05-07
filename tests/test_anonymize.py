from app.privacy.anonymize import msisdn_token, redact_features


def test_msisdn_token_stable():
    assert msisdn_token("216123") == msisdn_token("216123")
    assert msisdn_token("216123") != msisdn_token("216124")


def test_redact_features():
    row = {"MSISDN": "x", "NB_SOS": 1}
    assert "MSISDN" not in redact_features(row)

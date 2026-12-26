
def fTestJSONBody(bRunFullTests):
  from mHTTPProtocol import cRequest;

  oRequest = cRequest(sbURL=b"http://example.com")
  oRequest.fSetBody(b"{invalid: json}")
  assert oRequest.d0JSON_sValue_by_sName is None, \
      f"Expected None for invalid JSON body, got {oRequest.d0JSON_sValue_by_sName!a}";
  oRequest.fSetBody(b'{"valid": "json"}');
  assert oRequest.d0JSON_sValue_by_sName["valid"] == "json", \
      f"Expected valid JSON to result in a dictionary, got {oRequest.d0JSON_sValue_by_sName!a}";


def fTestChunkedEncoding(bRunFullTests):
  from mHTTPProtocol import cInvalidChunkSizeException, cRequest;

  oRequest = cRequest(sbURL=b"http://example.com");
  oRequest.fSetBodyChunks(asbData=[b""], bSetChunkedEncodingHeader=True);
  oProcessedRequest = cRequest.foDeserialize(oRequest.fsbSerialize())
  assert oProcessedRequest.fbHasChunkedEncodingHeader();
  try:
    oProcessedRequest.foChunkedDecodeData(b"ZZZ\r\n\r\n")
  except cInvalidChunkSizeException:
    return
  raise AssertionError("Expected exception for invalid chunked data");

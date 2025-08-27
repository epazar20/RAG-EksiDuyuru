package com.acme.kb.service;

import org.apache.tika.parser.AutoDetectParser;
import org.apache.tika.sax.BodyContentHandler;
import org.apache.tika.metadata.Metadata;
import org.apache.tika.parser.ParseContext;
import org.springframework.stereotype.Service;

import java.io.InputStream;

@Service
public class ParseService {
  public String extractText(InputStream in) throws Exception {
    var parser = new AutoDetectParser();
    var handler = new BodyContentHandler(-1);
    var metadata = new Metadata();
    var context = new ParseContext();
    parser.parse(in, handler, metadata, context);
    return handler.toString();
  }
}

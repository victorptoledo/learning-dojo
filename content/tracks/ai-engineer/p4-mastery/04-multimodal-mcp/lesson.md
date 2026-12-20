# Multimodal Models and the Model Context Protocol

Two shifts changed what an AI feature can do. Models now take **images, documents and audio** as
input, not only text. And the **Model Context Protocol (MCP)** gives them a standard way to reach
tools and data. This lesson covers how to build with both, what they cost, and how they fail.

## Seeing: images and documents

Vision-capable models accept images in the same message as text:

```json
{"role": "user", "content": [
  {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "iVBORw0..."}},
  {"type": "text", "text": "List every line item on this receipt as JSON."}
]}
```

- **Inputs**: images as base64 or URLs, PDFs as document blocks (pages are read as text and as
  images), screenshots for UI understanding and computer use.
- **Size and cost**: providers cap file size and dimensions and **resize** large images; image
  tokens grow with the pixel area until that limit. Downscale before sending, crop to the region
  that matters, and estimate tokens up front (the kata does this).
- **Good at**: describing scenes, reading charts and screenshots, extracting from forms and
  receipts, comparing images. **Weaker at**: exact counting, precise spatial measurements, small
  rotated text, faces and identity (often refused by policy).
- **Vision or OCR?** Classic OCR (Tesseract, cloud OCR) is cheaper and more predictable for
  plain text at volume; a vision model wins when layout and meaning matter. Many pipelines run
  OCR first and send the text plus the image only when needed.
- **Validate inputs**: sniff the real type from the bytes, enforce limits, strip metadata (EXIF
  GPS) before storage, and treat text inside images as untrusted: an image can carry a **prompt
  injection** just like a web page.

Image **generation** (diffusion models and image-capable LLMs) is a separate API family: prompts,
sizes, seeds, edits and masks, with content policies and provenance markers (C2PA) to label
outputs.

## Hearing and speaking

- **Speech-to-text** (Whisper-style models, cloud STT): transcription with timestamps and
  speaker diarisation; batch for recordings, streaming for live captions. Measure **word error
  rate** on your own audio (accents, jargon, noise).
- **Text-to-speech**: voices, speed, SSML-like control; latency to first audio matters for
  conversation.
- **Voice agents** chain STT → LLM → TTS, or use **speech-to-speech** realtime models over
  WebSockets or WebRTC. The budget is end-to-end latency (people notice pauses over about a
  second), barge-in (the user interrupts), and turn detection.
- Audio is personal data, and voices can be cloned: get consent, limit retention, and never let a
  cloned voice impersonate a real person.

## Evaluating multimodal features

Golden sets need images and audio with expected outputs, covering bad lighting, rotations,
handwriting, noise, other languages and adversarial content. Score field-level accuracy for
extraction, word error rate for speech, and keep a human review loop for low-confidence results.

## MCP: tools and data through one protocol

Before MCP, every application wrote its own integration for every tool. MCP standardises the
connection:

```text
 Host (IDE, chat app, agent) ──contains──▶ MCP client ──JSON-RPC──▶ MCP server ──▶ API, files, database
```

- **Primitives a server offers**: **tools** (functions the model can call, with JSON Schema
  inputs), **resources** (data the application can read, addressed by URI), and **prompts**
  (reusable templates the user can pick).
- **Primitives a client can offer** the server: **sampling** (the server asks the host's model
  for a completion), **roots** (which folders it may touch) and **elicitation** (asking the user
  for input).
- **Messages** are JSON-RPC 2.0: requests with an `id` get a result or an error; notifications
  have no `id` and get no reply. A session starts with `initialize`, where client and server
  agree on a **protocol version** and exchange capabilities, followed by the
  `notifications/initialized` notification.
- **Transports**: **stdio** for local servers started by the host, and **Streamable HTTP** for
  remote servers, which use OAuth-based authorisation.
- **Errors come in two kinds**: protocol errors (unknown method, bad request) are JSON-RPC
  errors; a tool that fails returns a normal result with `isError: true`, so the model can read
  the message and try again.

A tool call on the wire:

```json
{"jsonrpc": "2.0", "id": 7, "method": "tools/call",
 "params": {"name": "forecast", "arguments": {"city": "Recife"}}}

{"jsonrpc": "2.0", "id": 7,
 "result": {"content": [{"type": "text", "text": "{\"summary\": \"sunny\"}"}], "isError": false}}
```

In practice you write servers with an official SDK (Python, TypeScript, Java, C#, Go and
others), which handle the protocol while you write tool functions; the kata builds the core by
hand so the SDK stops being magic.

## MCP security

A server's tool descriptions and results go straight into the model's context, and tools act
with real credentials:

- **Trust servers like dependencies**: install from known publishers, pin versions, review what
  changes. **Tool poisoning** hides instructions in descriptions; a "rug pull" changes them after
  approval.
- **Least privilege**: scoped tokens per server, read-only where possible, `roots` to limit file
  access, no shared admin keys.
- **Human confirmation** for actions with side effects (send, delete, pay), and treat tool
  output as untrusted data (indirect prompt injection).
- **Remote servers**: OAuth with audience-bound tokens, no token passthrough to other services,
  and validate `Origin` headers on local HTTP servers.
- **Log every call** with its arguments and result, for audit and evaluation.

## Summary

- Send images and documents as content blocks; validate them, downscale and estimate their cost,
  and know where vision beats OCR and where it does not.
- Speech features are pipelines (or realtime models) judged by latency and word error rate, with
  consent around voices.
- MCP connects hosts to tools, resources and prompts over JSON-RPC with negotiated versions;
  tool failures are results, protocol failures are errors.
- Secure MCP like a supply chain plus an API: trusted servers, least privilege, confirmation for
  side effects and full logging.

## Further reading

- Claude Platform Docs, "Vision": <https://platform.claude.com/docs/en/build-with-claude/vision>
- Model Context Protocol specification: <https://modelcontextprotocol.io/specification/latest>
- MCP, "Tools" (protocol versus tool execution errors): <https://modelcontextprotocol.io/specification/latest/server/tools>
- MCP, "Security Best Practices": <https://modelcontextprotocol.io/specification/latest/basic/security_best_practices>
- OpenAI, "Whisper" paper, Radford et al. (2022): <https://arxiv.org/abs/2212.04356>
- C2PA, content credentials: <https://c2pa.org/>

# Lab 1 Demo Session Data

- `lab1-demo-session.json`: OpenCode session export containing session information and messages.
- `lab1-demo.db`: teaching SQLite database reconstructed from the retained session records using the OpenCode 2.2.0 schema.

The database preserves the original IDs, sequence numbers and contents of all 30 retained messages. Its schema matches OpenCode commit `1097e2668b1e08ad63bdf0b1c4860b9bc01e420c`. It is not a complete backup of the original runtime: internal events, instruction snapshots and persistent permission grants were not retained. Some required session metadata was reconstructed; unknown optional fields were left empty.

The session JSON was generated through OpenCode's native export command. Importing and exporting it in an isolated database preserved all 30 messages. The database passed integrity and foreign-key checks, and the message contents were checked against the Lab 1 Trace Demo.

Start with `session_v2` for session metadata and `session_message` for messages, ordered by `seq`. Tool calls and results are stored together inside an assistant message's `data.content`.

The lesson screenshot shows this database opened read-only in DB Browser for SQLite, filtered to message `msg_1c4e64667001ygJACbXGs9OVkU`. Its expanded `data` field contains the `write` call for `chunk_pdfs.py`. The call ID, `88827f2b-6206-4d3a-9551-bb526b54219c`, matches #14 Response and #15 Request in the Trace Demo. The screenshot is cropped to the table and cell viewer; metadata and time fields are collapsed in the viewer.

Inspect the downloaded database as a separate file; do not replace your own OpenCode database. No SQLite software is required to read the JSON export.

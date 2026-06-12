# Security

Project setup defaults to dry-run and writes only with `--apply`. It does not delete files, access the network, read secrets, upload data, or run push, tag, or release operations. Project_01 paths are blocked before reading. Stop and report path-boundary or unexpected-write risks through a private channel.

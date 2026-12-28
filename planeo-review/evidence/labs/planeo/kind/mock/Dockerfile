FROM golang:1.25-alpine@sha256:1ae0735f00daffa3aaf1363a5184c0d2dc55c78e3db4ec70241cdac97bf84b59 AS builder
RUN CGO_ENABLED=0 GOBIN=/bin/out go install github.com/kagent-dev/mockllm/cmd/mockllm@v0.1.0
FROM scratch
COPY --from=builder /bin/out/mockllm /mockllm
USER 65532:65532
ENTRYPOINT ["/mockllm", "--config", "/fixture/config.json"]

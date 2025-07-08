docker run --name log_agent ^
-e SECRET_KEY=abc -e FAKE_IP=1.1.1.1 -e AGENT_PROCESSOR_HOST=host.docker.internal -e AGENT_PROCESSOR_PORT=8000 ^
-v server_agent_logs:/agent/server_agent_logs -v /:/agent/logs --restart=always ^
-d forthey/agent:v1.0.0
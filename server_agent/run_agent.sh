docker run --name log_agent \
-e SECRET_KEY=abc -e FAKE_IP=1.1.1.1 -e AGENT_PROCESSOR_HOST=localhost -e AGENT_PROCESSOR_PORT=8000 \
-v server_agent_logs:/agent/server_agent_logs -v ./logs:/agent/logs --restart=always \
-d --network host forthey/agent:v1.0.0
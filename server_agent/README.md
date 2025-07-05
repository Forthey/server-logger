## Compile .proto file
In ./source:
```shell
 python -m grpc_tools.protoc -I ../../protos  --python_out=grpc --grpc_python_out=grpc ../../protos/agents.proto                  
```
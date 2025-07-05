## Compile .proto file
In ./source:
```shell
mkdir -p grpc_files 
python -m grpc_tools.protoc -I ../../protos  --python_out=grpc_files --grpc_python_out=grpc_files --pyi_out=grpc_files ../../protos/agents.proto                  
```
## Compile .proto file
In ./source:
```shell
python -m grpc_tools.protoc -I ../../protos  --python_out=grpc_files --grpc_python_out=grpc_files --pyi_out=grpc_files ../../protos/agents.proto                 
```
Then in `*_grpc.py` (`agents_pb2_grpc.py`) change
```python
import agents_pb2 as agents__pb2
```
to
```python
import grpc_files.agents_pb2 as agents__pb2
```

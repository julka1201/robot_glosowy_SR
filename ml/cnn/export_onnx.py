import torch
from cnn_model import AudioNet

model = AudioNet()
model.load_state_dict(torch.load("cnn/models/best_results_without_noise.pt",
                                 map_location="cpu", weights_only=True))
model.eval()

dummy = torch.zeros(1, 1, 49, 13)

torch.onnx.export(
    model, dummy, "cnn/models/audionet.onnx",
    input_names=["input"], output_names=["logits"],
    opset_version=13, do_constant_folding=True, dynamo=False,
)

print(model(dummy).shape)   # ma wyjść torch.Size([1, 7])
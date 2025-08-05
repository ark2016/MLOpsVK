import os, sys, subprocess, io, boto3, torch
from PIL import Image, ImageDraw
from transformers import ViTImageProcessor, ViTForImageClassification

# --- 0. зависимости ---------------------------------------------------------
try:
    import onnx, onnxruntime  # noqa: F401
except ImportError:
    print("→ installing onnx & onnxruntime …")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "onnx==1.15.0", "onnxruntime==1.17.0"])
    import onnx, onnxruntime  # noqa: F401

# --- 1. модель --------------------------------------------------------------
model_name = "google/vit-base-patch16-224"
processor = ViTImageProcessor.from_pretrained(model_name)
model = ViTForImageClassification.from_pretrained(model_name).eval()

# --- 2. входная картинка ----------------------------------------------------
IMG_PATH = "cat.jpg"
if not os.path.exists(IMG_PATH):
    # создаём простую заглушку 224×224
    img = Image.new("RGB", (224, 224), "white")
    d = ImageDraw.Draw(img); d.text((40, 100), "NO IMG", fill="black")
    buf = io.BytesIO(); img.save(buf, format="JPEG"); buf.seek(0)
    img = Image.open(buf)
else:
    img = Image.open(IMG_PATH).convert("RGB")

inputs = processor(images=img, return_tensors="pt")

# --- 3. ONNX‑экспорт --------------------------------------------------------
ONNX_PATH = "vit.onnx"
torch.onnx.export(
    model,
    (inputs["pixel_values"],),
    ONNX_PATH,
    input_names=["pixel_values"],
    output_names=["logits"],
    opset_version=17,
    dynamic_axes={"pixel_values": {0: "batch"}, "logits": {0: "batch"}},
)
print(f"✅ ONNX сохранён: {ONNX_PATH}")

# --- 4. Triton config -------------------------------------------------------
CONFIG = """\
name: "vit"
platform: "onnxruntime_onnx"
max_batch_size: 8

input [
  { name: "pixel_values", data_type: TYPE_FP32, dims: [3,224,224] }
]

output [
  { name: "logits", data_type: TYPE_FP32, dims: [1000] }
]

dynamic_batching {
  preferred_batch_size: [ 4, 8 ]
  max_queue_delay_microseconds: 100
}
"""
open("config.pbtxt", "w").write(CONFIG)
print("✅ config.pbtxt создан")

# --- 5. Загрузка в MinIO ----------------------------------------------------
s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:9000",
    aws_access_key_id="minio_admin",
    aws_secret_access_key="minio_password",
)

bucket = "image-classifier-repo"       # убедитесь, что он уже создан в MinIO
prefix = "standalone/vit/1/"
for file_ in ("vit.onnx", "config.pbtxt"):
    s3.upload_file(file_, bucket, prefix + file_)
    print(f"🟢 загружен {file_} → s3://{bucket}/{prefix}{file_}")

print("\n🎉  ViT модель готова для Triton!")
print("Перезапустите контейнер Triton (или подождите hot‑reload),")
print("и проверьте эндпоинт   http://localhost:9900/v2/models/vit")

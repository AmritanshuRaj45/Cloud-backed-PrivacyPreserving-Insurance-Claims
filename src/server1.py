
import tenseal as ts
import os, hashlib, requests
from aes_utils import load_key, decrypt_file, encrypt_file
from blockchain_utils import BlockchainClient
from s3_utils import upload_file, download_file
# 🌐 Deployed model API endpoint on EC2
API_URL = "http://16.170.227.40:8080/predict"

class HEServer:
    def compute_prediction(self, encrypted_data, context):
        print(f"🌐 Sending encrypted data to Cloud Model API: {API_URL}")

        payload = {
            "encrypted_data": encrypted_data.hex(),
            "context": context.serialize().hex()
        }

        response = requests.post(API_URL, json=payload)
        response.raise_for_status()
        response_json = response.json()

        encrypted_result_bytes = bytes.fromhex(response_json["encrypted_result"])
        print("✅ Received encrypted result from Cloud Model API.")
        return encrypted_result_bytes


def server_process():
    print("\n=== SERVER PROCESSING ===")

    try:
        # Download from S3
        print("\n📥 Downloading input files from S3...")
        download_file("client/encrypted_data.bin.aes", "src/encrypted_data.bin.aes")
        download_file("client/aes.key", "src/aes.key")

        temp_decrypted = "src/temp_decrypted.bin"
        temp_result = "src/temp_result.bin"
        output_encrypted = "src/encrypted_result.bin.aes"

        key = load_key("src/aes.key")
        decrypt_file("src/encrypted_data.bin.aes", temp_decrypted, key)

        with open("src/public_context.bin", "rb") as f:
            context = ts.context_from(f.read())
        with open(temp_decrypted, "rb") as f:
            encrypted_data = f.read()

        server = HEServer()
        encrypted_result = server.compute_prediction(encrypted_data, context)

        with open(temp_result, "wb") as f:
            f.write(encrypted_result)
        encrypt_file(temp_result, output_encrypted, key)

        # Blockchain log
        with open(temp_decrypted, "rb") as f:
            data_hash = hashlib.sha256(f.read()).hexdigest()
        with open(temp_result, "rb") as f:
            result_hash = hashlib.sha256(f.read()).hexdigest()

        blockchain = BlockchainClient()
        tx_receipt = blockchain.log_computation(data_hash, result_hash)
        print(f"\n🔗 Blockchain TX Hash: {tx_receipt.hex()}")

        print("\n📤 Uploading result to S3...")
        upload_file(output_encrypted, "server/encrypted_result.bin.aes")

        os.remove(temp_decrypted)
        os.remove(temp_result)

        print("\n✅ Computation complete and result uploaded to S3.")

    except Exception as e:
        print(f"\n❌ Server processing failed: {e}")


if __name__ == "__main__":
    server_process()

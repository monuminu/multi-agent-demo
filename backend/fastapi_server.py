import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv('azure.env', override=True)

if __name__ == "__main__":
    print("Starting FastAPI server...")
    print("Access the API at http://localhost:8080")
    print("API Documentation available at http://localhost:8080/docs")
    uvicorn.run("app:app", host="0.0.0.0", port=8080, reload=True)
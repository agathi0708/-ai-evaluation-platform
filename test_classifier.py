from app.services.classifier_service import classify_with_ai

prompt = input("Enter a prompt: ")

category = classify_with_ai(prompt)

print("Category:", category)
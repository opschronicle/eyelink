from app import create_app

app = create_app()

if __name__ == "__main__":
    import os
    app.run(port=int(os.environ.get("PORT", 3008)), debug=True)

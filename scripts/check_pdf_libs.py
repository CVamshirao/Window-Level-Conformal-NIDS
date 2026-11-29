for m in ["pypdf", "pypdf2", "pdfplumber", "fitz", "pypdfium2"]:
    try:
        __import__(m)
        print(f"{m} installed")
    except ImportError:
        pass


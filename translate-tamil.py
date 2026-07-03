#!/usr/bin/env python3
"""
Script to translate English text to Tamil using Google Translate API
"""

from googletrans import Translator

def translate_to_tamil(text):
    """
    Translate English text to Tamil
    
    Args:
        text (str): The English text to translate
        
    Returns:
        str: The translated Tamil text
    """
    translator = Translator()
    try:
        translation = translator.translate(text, src='en', dest='ta')
        return translation.text
    except Exception as e:
        return f"Translation error: {str(e)}"

def main():
    # Example paragraph to translate
    english_paragraph = """
    Question: Who is the first and chiefest being?
    Answer: God is the first and chiefest being.
    """
    
    print("English Text:")
    print("-" * 50)
    print(english_paragraph.strip())
    print("\n")
    
    print("Tamil Translation:")
    print("-" * 50)
    tamil_translation = translate_to_tamil(english_paragraph)
    print(tamil_translation)
    print("\n")
    
    # Interactive mode
    print("=" * 50)
    print("Interactive Translation Mode")
    print("=" * 50)
    
    while True:
        user_input = input("\nEnter English text to translate (or 'quit' to exit): ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("Goodbye!")
            break
            
        if user_input:
            tamil_text = translate_to_tamil(user_input)
            print(f"\nTamil: {tamil_text}")
        else:
            print("Please enter some text to translate.")

if __name__ == "__main__":
    main()

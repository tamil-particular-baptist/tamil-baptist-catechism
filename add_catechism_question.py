#!/usr/bin/env python3
"""
Script to add or update catechism questions in index.html
Translates English to Tamil and inserts into the proper HTML structure
"""

import re
import argparse
import os
from datetime import datetime
import json
import importlib

translate_tamil = importlib.import_module("translate-tamil")
translate_to_tamil = translate_tamil.translate_to_tamil

def backup_file(file_path):
    """
    Create a backup of the file before modifying
    
    Args:
        file_path (str): Path to the file to backup
        
    Returns:
        str: Path to the backup file
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = f"{file_path}.backup_{timestamp}"
    
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        with open(backup_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"📁 Backup created: {backup_path}")
        return backup_path
    return None

def validate_question_exists(html_file, question_number):
    """
    Check if a question already exists
    
    Args:
        html_file (str): Path to the HTML file
        question_number (int): Question number to check
        
    Returns:
        bool: True if question exists
    """
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    pattern = rf'<span class="question-number">{question_number}</span>'
    return bool(re.search(pattern, content))

def create_qa_html(question_number, english_question, english_answer, tamil_question=None, tamil_answer=None):
    """
    Create the HTML structure for a Q&A item
    
    Args:
        question_number (int): The question number
        english_question (str): English question text
        english_answer (str): English answer text
        tamil_question (str, optional): Tamil question text (will translate if not provided)
        tamil_answer (str, optional): Tamil answer text (will translate if not provided)
        
    Returns:
        str: The complete HTML for the Q&A item
    """
    # Translate if Tamil versions not provided
    if tamil_question is None:
        print(f"Translating question {question_number}...")
        tamil_question = translate_to_tamil(english_question)
    
    if tamil_answer is None:
        print(f"Translating answer {question_number}...")
        tamil_answer = translate_to_tamil(english_answer)
    
    # Create the HTML structure with extra newline for proper spacing
    html = f"""
        
        <div class="qa-item">
            <span class="question-number">{question_number}</span>
            <div class="tamil-column">
                <div class="tamil-question">{tamil_question}</div>
                <div class="tamil-answer">{tamil_answer}</div>
            </div>
            <div class="english-column">
                <div class="question">{english_question}</div>
                <div class="answer">{english_answer}</div>
            </div>
            <div class="verses-section">
                <button class="verses-toggle" onclick="toggleVerses(this)">📖 View Scripture References</button>
                <div class="verses-content">
                    <!-- Add scripture references here -->
                </div>
            </div>
        </div>"""
    return html

def find_question_position(html_content, question_number):
    """
    Find where to insert or update the question in the HTML
    
    Args:
        html_content (str): The HTML content
        question_number (int): The question number to find
        
    Returns:
        tuple: (start_index, end_index) or (None, None) if not found
    """
    # Pattern to find the question
    pattern = rf'<div class="qa-item">\s*<span class="question-number">{question_number}</span>'
    match = re.search(pattern, html_content)
    
    if match:
        start = match.start()
        # Find the closing </div> for this qa-item
        # Count divs to find the matching closing tag
        end = find_matching_div_end(html_content, match.end())
        if end is not None:
            return (start, end)
        return (start, len(html_content))

    return (None, None)

def find_matching_div_end(html_content, pos):
    """
    Starting just after an opening <div ...> tag (div_count already at 1),
    scan forward counting nested divs -- recognizing both '<div ...>' and
    bare '<div>' forms -- and return the index right after the matching
    closing </div>. Returns None if no match is found.
    """
    div_count = 1
    while div_count > 0 and pos < len(html_content):
        if html_content[pos:pos+4] == '<div' and pos + 4 < len(html_content) and html_content[pos+4] in (' ', '>'):
            div_count += 1
            pos += 4
        elif html_content[pos:pos+6] == '</div>':
            div_count -= 1
            if div_count == 0:
                return pos + 6
            pos += 6
        else:
            pos += 1
    return None

def find_last_reference_item_end(section_html):
    """
    Find the end index (within section_html) of the last top-level
    <div class="reference-item"> block, using correct nested-div matching.
    Returns None if there are no reference-item blocks.
    """
    starts = [m.end() for m in re.finditer(r'<div class="reference-item">', section_html)]
    if not starts:
        return None
    last_start = starts[-1]
    end = find_matching_div_end(section_html, last_start)
    return end

def insert_or_update_question(html_file, question_number, english_question, english_answer, 
                              tamil_question=None, tamil_answer=None):
    """
    Insert or update a catechism question in the HTML file
    
    Args:
        html_file (str): Path to the HTML file
        question_number (int): The question number
        english_question (str): English question text
        english_answer (str): English answer text
        tamil_question (str, optional): Tamil question text
        tamil_answer (str, optional): Tamil answer text
    """
    # Read the HTML file
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Create the new Q&A HTML
    new_qa_html = create_qa_html(question_number, english_question, english_answer, 
                                  tamil_question, tamil_answer)
    
    # Check if question already exists
    start, end = find_question_position(html_content, question_number)
    
    if start is not None:
        # Update existing question
        print(f"Updating question {question_number}...")
        new_content = html_content[:start] + new_qa_html + html_content[end:]
    else:
        # Insert new question
        print(f"Inserting new question {question_number}...")
        
        # Find where to insert (after the previous question)
        if question_number > 1:
            prev_start, prev_end = find_question_position(html_content, question_number - 1)
            if prev_end is not None:
                # Skip two more </div> tags after the question's closing div
                pos = prev_end
                divs_to_skip = 2
                while divs_to_skip > 0 and pos < len(html_content):
                    if html_content[pos:pos+6] == '</div>':
                        divs_to_skip -= 1
                        pos += 6
                    else:
                        pos += 1
                new_content = html_content[:pos] + new_qa_html + html_content[pos:]
            else:
                # Try to find the last existing question before this one
                print(f"Question {question_number - 1} not found. Looking for last existing question...")
                prev_end = None
                for q_num in range(question_number - 2, 0, -1):
                    prev_start, prev_end = find_question_position(html_content, q_num)
                    if prev_end is not None:
                        print(f"Found question {q_num}, inserting after it.")
                        break
                
                if prev_end is not None:
                    # Skip two more </div> tags after the question's closing div
                    pos = prev_end
                    divs_to_skip = 2
                    while divs_to_skip > 0 and pos < len(html_content):
                        if html_content[pos:pos+6] == '</div>':
                            divs_to_skip -= 1
                            pos += 6
                        else:
                            pos += 1
                    new_content = html_content[:pos] + new_qa_html + html_content[pos:]
                else:
                    print(f"Warning: Could not find any previous questions. Appending to end.")
                    # Find the closing body tag and insert before it
                    body_end = html_content.rfind('</body>')
                    if body_end != -1:
                        new_content = html_content[:body_end] + new_qa_html + html_content[body_end:]
                    else:
                        new_content = html_content + new_qa_html
        else:
            # First question - insert after opening body tag
            body_start = html_content.find('<body>')
            if body_start != -1:
                insert_pos = html_content.find('>', body_start) + 1
                new_content = html_content[:insert_pos] + new_qa_html + html_content[insert_pos:]
            else:
                new_content = html_content + new_qa_html
    
    # Write back to file
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"✓ Successfully processed question {question_number}")

def create_reference_html(ref_number, english_ref_text, english_verse_ref, english_verse, 
                         tamil_verse_ref, tamil_verse):
    """
    Create the HTML structure for a scripture reference
    
    Args:
        ref_number (int): The reference number (superscript number)
        english_ref_text (str): Reference text like "John 4:24" or "Job 11:7-9"
        english_verse_ref (str): The verse reference for display (e.g., "John 4:24")
        english_verse (str): The English verse text
        tamil_verse_ref (str): The Tamil verse reference (e.g., "யோவான் 4:24")
        tamil_verse (str): The Tamil verse text
        
    Returns:
        str: The complete HTML for the reference item
    """
    html = f"""<div class="reference-item">
                        <button class="reference-toggle" onclick="toggleReference(this)">
                            <sup>{ref_number}</sup> Reference {ref_number}: {english_ref_text}
                        </button>
                        <div class="reference-content">
                            <div class="verse-columns">
                                <div>
                                    <div class="verse-column-header">Tamil - தமிழ்</div>
                                    <div class="verse">
                                        <div class="verse-reference">{tamil_verse_ref}</div>
                                        <div class="verse-text">{tamil_verse}</div>
                                    </div>
                                </div>
                                <div>
                                    <div class="verse-column-header">English</div>
                                    <div class="verse">
                                        <div class="verse-reference">{english_verse_ref}</div>
                                        <div class="verse-text">{english_verse}</div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
"""
    return html

def add_reference_to_question(html_file, question_number, ref_number, english_ref_text, 
                              english_verse_ref, english_verse, tamil_verse_ref, tamil_verse):
    """
    Add a scripture reference to a specific catechism question
    
    Args:
        html_file (str): Path to the HTML file
        question_number (int): The question number to add the reference to
        ref_number (int): The reference number (superscript number)
        english_ref_text (str): Reference text like "John 4:24"
        english_verse_ref (str): The verse reference for display
        english_verse (str): The English verse text
        tamil_verse_ref (str): The Tamil verse reference
        tamil_verse (str): The Tamil verse text
    """
    # Read the HTML file
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Create the new reference HTML
    new_ref_html = create_reference_html(ref_number, english_ref_text, english_verse_ref, 
                                         english_verse, tamil_verse_ref, tamil_verse)
    
    # Find the question
    start, end = find_question_position(html_content, question_number)
    
    if start is None:
        print(f"Error: Question {question_number} not found!")
        return False
    
    # Extract the question section
    question_section = html_content[start:end]
    
    # Find the verses-content div within this question
    verses_content_pattern = r'<div class="verses-content">\s*'
    match = re.search(verses_content_pattern, question_section)
    
    if not match:
        print(f"Error: Could not find verses-content section in question {question_number}")
        return False
    
    # Calculate the insertion position in the full HTML
    insert_pos = start + match.end()
    
    # Check if there are already reference-items in this question
    existing_refs = re.findall(r'<div class="reference-item">', question_section)
    
    if len(existing_refs) > 0:
        # There are existing references - insert after the last one,
        # using correct nested-div matching (handles bare <div> wrappers).
        last_ref_end = find_last_reference_item_end(question_section)
        if last_ref_end is not None:
            actual_insert_pos = start + last_ref_end
            # Insert with newline and proper indentation
            new_content = html_content[:actual_insert_pos] + '\n                    ' + new_ref_html + html_content[actual_insert_pos:]
        else:
            # Fallback - insert after verses-content opening
            new_content = html_content[:insert_pos] + '\n                    ' + new_ref_html + html_content[insert_pos:]
    elif '<!-- Add scripture references here -->' in question_section:
        # Replace the comment, including its leading whitespace on the line
        comment_line_pattern = r'([ \t]*)<!-- Add scripture references here -->'
        match = re.search(comment_line_pattern, question_section)
        if match:
            # Get position of the whitespace before comment (not including newline)
            actual_insert_pos = start + match.start()
            comment_end = start + match.end()
            # Insert reference with the same leading whitespace
            leading_spaces = match.group(1)
            new_content = html_content[:actual_insert_pos] + leading_spaces + new_ref_html + html_content[comment_end:]
        else:
            # Fallback if regex doesn't match
            comment_pos = question_section.find('<!-- Add scripture references here -->')
            actual_insert_pos = start + comment_pos
            comment_end = actual_insert_pos + len('<!-- Add scripture references here -->')
            new_content = html_content[:actual_insert_pos] + new_ref_html + html_content[comment_end:]
    else:
        # Insert after verses-content opening tag with proper indentation
        # Need to add the reference with 20 spaces (4 spaces more than verses-content)
        new_content = html_content[:insert_pos] + '\n                    ' + new_ref_html + html_content[insert_pos:]
    
    # Write back to file
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"✓ Successfully added reference {ref_number} to question {question_number}")
    return True

def add_multiple_verses_reference(html_file, question_number, ref_number, english_ref_text,
                                  verses_data):
    """
    Add a scripture reference with multiple verses to a specific catechism question
    
    Args:
        html_file (str): Path to the HTML file
        question_number (int): The question number to add the reference to
        ref_number (int): The reference number (superscript number)
        english_ref_text (str): Reference text like "Isaiah 44:6, 48:12; Psalm 97:9"
        verses_data (list): List of dictionaries with keys:
                           - english_ref: verse reference (e.g., "Isaiah 44:6")
                           - english_text: English verse text
                           - tamil_ref: Tamil verse reference
                           - tamil_text: Tamil verse text
    """
    # Build the verses HTML
    tamil_verses_html = ""
    english_verses_html = ""
    
    for verse in verses_data:
        tamil_verses_html += f"""                                    <div class="verse">
                                        <div class="verse-reference">{verse['tamil_ref']}</div>
                                        <div class="verse-text">{verse['tamil_text']}</div>
                                    </div>
"""
        english_verses_html += f"""                                    <div class="verse">
                                        <div class="verse-reference">{verse['english_ref']}</div>
                                        <div class="verse-text">{verse['english_text']}</div>
                                    </div>
"""
    
    # Create the complete reference HTML
    html = f"""<div class="reference-item">
                        <button class="reference-toggle" onclick="toggleReference(this)">
                            <sup>{ref_number}</sup> Reference {ref_number}: {english_ref_text}
                        </button>
                        <div class="reference-content">
                            <div class="verse-columns">
                                <div>
                                    <div class="verse-column-header">Tamil - தமிழ்</div>
{tamil_verses_html}                                </div>
                                <div>
                                    <div class="verse-column-header">English</div>
{english_verses_html}                                </div>
                            </div>
                        </div>
                    </div>
"""
    
    # Read the HTML file
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Find the question
    start, end = find_question_position(html_content, question_number)
    
    if start is None:
        print(f"Error: Question {question_number} not found!")
        return False
    
    # Extract the question section
    question_section = html_content[start:end]
    
    # Find the verses-content div within this question
    verses_content_pattern = r'<div class="verses-content">\s*'
    match = re.search(verses_content_pattern, question_section)
    
    if not match:
        print(f"Error: Could not find verses-content section in question {question_number}")
        return False
    
    # Calculate the insertion position
    insert_pos = start + match.end()
    
    # Check if there are already reference-items in this question
    existing_refs = re.findall(r'<div class="reference-item">', question_section)
    
    if len(existing_refs) > 0:
        # There are existing references - insert after the last one,
        # using correct nested-div matching (handles bare <div> wrappers).
        last_ref_end = find_last_reference_item_end(question_section)
        if last_ref_end is not None:
            actual_insert_pos = start + last_ref_end
            new_content = html_content[:actual_insert_pos] + '\n                    ' + html + html_content[actual_insert_pos:]
        else:
            # Fallback
            new_content = html_content[:insert_pos] + '\n                    ' + html + html_content[insert_pos:]
    elif '<!-- Add scripture references here -->' in question_section:
        # Replace the comment, including its leading whitespace on the line
        comment_line_pattern = r'([ \t]*)<!-- Add scripture references here -->'
        match_comment = re.search(comment_line_pattern, question_section)
        if match_comment:
            # Get position of the whitespace before comment (not including newline)
            actual_insert_pos = start + match_comment.start()
            comment_end = start + match_comment.end()
            # Insert reference with the same leading whitespace
            leading_spaces = match_comment.group(1)
            new_content = html_content[:actual_insert_pos] + leading_spaces + html + html_content[comment_end:]
        else:
            # Fallback if regex doesn't match
            comment_pos = question_section.find('<!-- Add scripture references here -->')
            actual_insert_pos = start + comment_pos
            comment_end = actual_insert_pos + len('<!-- Add scripture references here -->')
            new_content = html_content[:actual_insert_pos] + html + html_content[comment_end:]
    else:
        # Insert after verses-content opening tag with proper indentation
        new_content = html_content[:insert_pos] + '\n                    ' + html + html_content[insert_pos:]
    
    # Write back to file
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"✓ Successfully added reference {ref_number} (with {len(verses_data)} verses) to question {question_number}")
    return True

def main():
    """
    CLI entry point with argparse and interactive modes
    """
    parser = argparse.ArgumentParser(
        description='Add or update catechism questions and scripture references',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode (recommended for beginners)
  python3 add_catechism_question.py --interactive
  
  # Add a question via command line
  python3 add_catechism_question.py --question 11 --en-q "What is God?" --en-a "God is a spirit"
  
  # Batch process from JSON file
  python3 add_catechism_question.py --json questions.json
  
  # Run examples (original behavior)
  python3 add_catechism_question.py --examples
        """
    )
    
    parser.add_argument('-i', '--interactive', action='store_true',
                       help='Interactive mode for adding questions')
    parser.add_argument('-r', '--add-reference', action='store_true',
                       help='Interactive mode for adding scripture references')
    parser.add_argument('-q', '--question', type=int,
                       help='Question number')
    parser.add_argument('--en-q', '--english-question',
                       help='English question text')
    parser.add_argument('--en-a', '--english-answer',
                       help='English answer text')
    parser.add_argument('--ta-q', '--tamil-question',
                       help='Tamil question text (optional, will auto-translate)')
    parser.add_argument('--ta-a', '--tamil-answer',
                       help='Tamil answer text (optional, will auto-translate)')
    parser.add_argument('--json', type=str,
                       help='JSON file for batch processing')
    parser.add_argument('--examples', action='store_true',
                       help='Run the example code (original behavior)')
    parser.add_argument('--no-backup', action='store_true',
                       help='Skip creating backup files')
    
    args = parser.parse_args()
    
    # Interactive mode
    if args.interactive:
        interactive_add_question()
        return
    
    # Add reference mode
    if args.add_reference:
        interactive_add_reference()
        return
    
    # Batch JSON mode
    if args.json:
        if os.path.exists(args.json):
            load_from_json(args.json)
        else:
            print(f"❌ Error: File '{args.json}' not found")
        return
    
    # Command-line mode
    if args.question and args.en_q and args.en_a:
        html_file = 'templates/index.html'
        
        if not args.no_backup:
            backup_file(html_file)
        
        if validate_question_exists(html_file, args.question):
            print(f"⚠️  Question {args.question} already exists. Overwriting...")
        
        insert_or_update_question(
            html_file,
            args.question,
            args.en_q,
            args.en_a,
            args.ta_q,
            args.ta_a
        )
        print("✓ Done!")
        return
    
    # Examples mode (original behavior)
    if args.examples:
        run_examples()
        return
    
    # No arguments - show help
    parser.print_help()

def interactive_add_question():
    """
    Interactive mode to add a catechism question
    """
    print("\n" + "=" * 60)
    print("INTERACTIVE MODE: Add Catechism Question")
    print("=" * 60)
    
    html_file = 'templates/index.html'
    
    # Get question number
    while True:
        try:
            q_num = int(input("\nEnter question number: "))
            if validate_question_exists(html_file, q_num):
                overwrite = input(f"⚠️  Question {q_num} already exists. Overwrite? (yes/no): ").lower()
                if overwrite != 'yes':
                    continue
            break
        except ValueError:
            print("Please enter a valid number")
    
    # Get English text
    print("\nEnter English question:")
    english_q = input("> ").strip()
    
    print("\nEnter English answer:")
    english_a = input("> ").strip()
    
    # Ask about Tamil translation
    use_auto = input("\nAuto-translate to Tamil? (yes/no): ").lower()
    
    tamil_q = None
    tamil_a = None
    
    if use_auto != 'yes':
        print("\nEnter Tamil question:")
        tamil_q = input("> ").strip()
        print("\nEnter Tamil answer:")
        tamil_a = input("> ").strip()
    
    # Confirm
    print("\n" + "=" * 60)
    print("PREVIEW:")
    print("=" * 60)
    print(f"Question {q_num}:")
    print(f"English Q: {english_q}")
    print(f"English A: {english_a}")
    if tamil_q:
        print(f"Tamil Q: {tamil_q}")
        print(f"Tamil A: {tamil_a}")
    else:
        print("Tamil: [Will auto-translate]")
    print("=" * 60)
    
    confirm = input("\nProceed with this entry? (yes/no): ").lower()
    if confirm == 'yes':
        backup_file(html_file)
        insert_or_update_question(html_file, q_num, english_q, english_a, tamil_q, tamil_a)
        print("✓ Question added successfully!")
        return True
    else:
        print("❌ Cancelled")
        return False

def interactive_add_reference():
    """
    Interactive mode to add a scripture reference
    """
    print("\n" + "=" * 60)
    print("INTERACTIVE MODE: Add Scripture Reference")
    print("=" * 60)
    
    html_file = 'templates/index.html'
    
    # Get question number
    q_num = int(input("\nWhich question number? "))
    if not validate_question_exists(html_file, q_num):
        print(f"❌ Error: Question {q_num} does not exist!")
        return False
    
    # Get reference details
    ref_num = int(input("Reference number (superscript): "))
    ref_text = input("Reference text (e.g., 'John 4:24'): ").strip()
    
    # Ask about multiple verses
    multiple = input("Multiple verses? (yes/no): ").lower()
    
    if multiple == 'yes':
        verses_data = []
        while True:
            print(f"\n--- Verse {len(verses_data) + 1} ---")
            eng_ref = input("English reference (e.g., 'John 4:24'): ").strip()
            eng_text = input("English text: ").strip()
            tam_ref = input("Tamil reference: ").strip()
            tam_text = input("Tamil text: ").strip()
            
            verses_data.append({
                'english_ref': eng_ref,
                'english_text': eng_text,
                'tamil_ref': tam_ref,
                'tamil_text': tam_text
            })
            
            more = input("\nAdd another verse? (yes/no): ").lower()
            if more != 'yes':
                break
        
        # Confirm and add
        print(f"\n📝 Adding reference {ref_num} with {len(verses_data)} verses to question {q_num}")
        confirm = input("Proceed? (yes/no): ").lower()
        if confirm == 'yes':
            backup_file(html_file)
            add_multiple_verses_reference(html_file, q_num, ref_num, ref_text, verses_data)
            return True
    else:
        # Single verse
        eng_ref = input("English verse reference: ").strip()
        eng_text = input("English verse text: ").strip()
        tam_ref = input("Tamil verse reference: ").strip()
        tam_text = input("Tamil verse text: ").strip()
        
        confirm = input(f"\nAdd reference {ref_num} to question {q_num}? (yes/no): ").lower()
        if confirm == 'yes':
            backup_file(html_file)
            add_reference_to_question(html_file, q_num, ref_num, ref_text, eng_ref, eng_text, tam_ref, tam_text)
            return True
    
    print("❌ Cancelled")
    return False

def load_from_json(json_file):
    """
    Load questions and references from a JSON file for batch processing
    
    JSON format:
    {
        "questions": [
            {
                "number": 11,
                "english_question": "...",
                "english_answer": "...",
                "tamil_question": "...",  // optional
                "tamil_answer": "...",    // optional
                "references": [
                    {
                        "number": 1,
                        "text": "Genesis 1:1",
                        "verses": [...]
                    }
                ]
            }
        ]
    }
    """
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    html_file = 'templates/index.html'
    backup_file(html_file)
    
    for q in data.get('questions', []):
        print(f"\n📝 Processing Question {q['number']}...")
        insert_or_update_question(
            html_file,
            q['number'],
            q['english_question'],
            q['english_answer'],
            q.get('tamil_question'),
            q.get('tamil_answer')
        )
        
        # Add references if any
        for ref in q.get('references', []):
            if len(ref['verses']) > 1:
                add_multiple_verses_reference(
                    html_file,
                    q['number'],
                    ref['number'],
                    ref['text'],
                    ref['verses']
                )
            elif len(ref['verses']) == 1:
                v = ref['verses'][0]
                add_reference_to_question(
                    html_file,
                    q['number'],
                    ref['number'],
                    ref['text'],
                    v['english_ref'],
                    v['english_text'],
                    v['tamil_ref'],
                    v['tamil_text']
                )
    
    print("\n✓ Batch processing complete!")

def run_examples():
    """
    Run example code with hardcoded data
    """
    # Example: Add or update a catechism question
    
    # Configuration
    question_number = 12
    english_question = "What are God's works of creation?"
    english_answer = "God's works of creation are his making all things of nothing, by the word of his power, in the space of six days, and all very good."
    
    # Optional: Provide pre-translated Tamil text if you have it
    tamil_question = None  # Will auto-translate if None
    tamil_answer = None    # Will auto-translate if None
    
    html_file = 'templates/index.html'
    
    print("=" * 60)
    print("Catechism Question Updater")
    print("=" * 60)
    print(f"Question Number: {question_number}")
    print(f"English Question: {english_question}")
    print(f"English Answer: {english_answer}")
    print("=" * 60)
    
    # Insert or update the question
    insert_or_update_question(
        html_file=html_file,
        question_number=question_number,
        english_question=english_question,
        english_answer=english_answer,
        tamil_question=tamil_question,
        tamil_answer=tamil_answer
    )
    
    print("\n" + "=" * 60)
    print("Example: Adding a Scripture Reference")
    print("=" * 60)
    
    # Example 1: Single verse reference
    add_reference_to_question(
        html_file='templates/index.html',
        question_number=12,
        ref_number=1,
        english_ref_text="Genesis 1:1",
        english_verse_ref="Genesis 1:1",
        english_verse="In the beginning, God created the heavens and the earth.",
        tamil_verse_ref="ஆதியாகமம் 1:1",
        tamil_verse="ஆதியிலே தேவன் வானத்தையும் பூமியையும் சிருஷ்டித்தார்."
    )
    
    print("\n" + "=" * 60)
    print("Example: Adding Multiple Verses Reference")
    print("=" * 60)
    
    # Example 2: Multiple verses in one reference
    verses_data = [
        {
            'english_ref': 'Hebrews 11:3',
            'english_text': 'By faith we understand that the universe was created by the word of God, so that what is seen was not made out of things that are visible.',
            'tamil_ref': 'எபிரெயர் 11:3',
            'tamil_text': 'விசுவாசத்தினாலே உலகங்கள் தேவனுடைய வார்த்தையினால் உண்டாக்கப்பட்டதென்றும், இவ்விதமாய்க் காணப்படுகிறவைகள் தோன்றப்படுகிறவைகளால் உண்டாகவில்லையென்றும் அறிந்திருக்கிறோம்.'
        },
        {
            'english_ref': 'Revelation 4:11',
            'english_text': 'Worthy are you, our Lord and God, to receive glory and honor and power, for you created all things, and by your will they existed and were created.',
            'tamil_ref': 'வெளிப்படுத்தின விசேஷம் 4:11',
            'tamil_text': 'கர்த்தாவே, நீர் மகிமையையும் கனத்தையும் வல்லமையையும் பெற்றுக்கொள்ள பாத்திரராயிருக்கிறீர்; ஏனெனில் நீரே சகலத்தையும் சிருஷ்டித்தீர், உம்முடைய சித்தத்தினாலே அவைகள் இருந்து, சிருஷ்டிக்கப்பட்டது என்றார்கள்.'
        }
    ]
    
    add_multiple_verses_reference(
        html_file='templates/index.html',
        question_number=12,
        ref_number=2,
        english_ref_text="Hebrews 11:3; Revelation 4:11",
        verses_data=verses_data
    )
    
    print("\n✓ Done!")

if __name__ == '__main__':
    main()

import re

html = '''                <div class="verses-content">
                    <!-- Add scripture references here -->
                </div>'''

pattern = r'(\s*)<!-- Add scripture references here -->'
match = re.search(pattern, html)
if match:
    print('Match found')
    print(f'Group 0 (full match): {repr(match.group(0))}')
    print(f'Group 1 (leading spaces): {repr(match.group(1))}')
    print(f'Length of group 1: {len(match.group(1))}')
    print(f'Has newline: {chr(10) in match.group(1)}')

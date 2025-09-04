import tkinter as tk
from tkinter import messagebox
import threading
import queue  # For thread-safe communication
from backend.core_agent.agent import OpenRouterAgent  # Import the agent module
import tkinter.ttk as ttk  # Add this import for themed widgets
import re  # For markdown parsing

# GUI class for the chatbot interface
class ChatbotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ChatGPT-Style Chatbot")
        self.root.configure(bg='#000')  # Black background
        self.agent = OpenRouterAgent()  # Instantiate the agent here
        self.last_bot_message = ""  # Store the original markdown text of the last bot message
        
        # Redesign the main layout for a more modern structure
        self.root.geometry('1000x700')  # Set a default window size for better responsiveness
        # Configure ttk styles with color hierarchy
        PRIMARY_COLOR = '#1DB954'  # Primary color
        SECONDARY_COLOR = '#1A1A1A'  # Secondary color
        TERTIARY_COLOR = '#000000'  # Tertiary color
        TERTIARY_BACKGROUND = '#121212'  # Tertiary background
        ENTRY_BACKGROUND = '#1A1A1A'  # For entry fields

        style = ttk.Style()  # Moved inside the class for organization
        style.theme_use('clam')
        style.configure('TFrame', background=TERTIARY_BACKGROUND, foreground='#FFFFFF')
        style.configure('Primary.TButton', background=PRIMARY_COLOR, foreground=TERTIARY_COLOR, bordercolor=PRIMARY_COLOR)
        style.configure('Secondary.TButton', background=SECONDARY_COLOR, foreground='#FFFFFF', bordercolor=SECONDARY_COLOR)
        style.configure('Tertiary.TButton', background=TERTIARY_COLOR, foreground='#FFFFFF', bordercolor=TERTIARY_COLOR)
        style.configure('TEntry', fieldbackground=ENTRY_BACKGROUND, foreground='#FFFFFF')

        self.main_frame = ttk.Frame(self.root, padding='10', style='TFrame')  # Tertiary background
        self.main_frame.pack(fill='both', expand=True)

        self.sidebar_frame = ttk.Frame(self.main_frame, width=200, style='TFrame')  # Modernize sidebar with ttk
        self.sidebar_frame.pack(side='right', fill='y')

        self.clear_button = ttk.Button(self.sidebar_frame, text='Clear Chat', command=self.clear_chat, style='Secondary.TButton')  # Secondary color
        self.clear_button.pack(pady=10, padx=10)

        self.help_button = ttk.Button(self.sidebar_frame, text='Help', command=self.show_help, style='Secondary.TButton')  # Secondary color
        self.help_button.pack(pady=10, padx=10)

        self.save_button = ttk.Button(self.sidebar_frame, text='Save Last', command=self.save_last_message, style='Secondary.TButton')  # Secondary color
        self.save_button.pack(pady=10, padx=10)

        # Create a frame for chat display with scrollbar
        self.chat_frame = ttk.Frame(self.main_frame, style='TFrame')
        self.chat_frame.pack(side='top', fill='both', expand=True, padx=10, pady=10)

        # Chat display with scrollbar
        self.chat_display = tk.Text(self.chat_frame, state='disabled', width=80, height=25, bg='#121212', fg='#FFFFFF', insertbackground='#FFFFFF', font=('Arial', 12), wrap='word')
        self.chat_scrollbar = ttk.Scrollbar(self.chat_frame, orient='vertical', command=self.chat_display.yview)
        self.chat_display.configure(yscrollcommand=self.chat_scrollbar.set)

        # Configure markdown-style text tags
        self.chat_display.tag_configure('bold', font=('Arial', 12, 'bold'))
        self.chat_display.tag_configure('italic', font=('Arial', 12, 'italic'))
        self.chat_display.tag_configure('code', font=('Courier', 11), background='#2A2A2A', foreground='#FFA500')
        self.chat_display.tag_configure('code_block', font=('Courier', 10), background='#1A1A1A', foreground='#87CEEB')
        self.chat_display.tag_configure('header1', font=('Arial', 16, 'bold'), foreground='#1DB954')
        self.chat_display.tag_configure('header2', font=('Arial', 14, 'bold'), foreground='#1DB954')
        self.chat_display.tag_configure('header3', font=('Arial', 12, 'bold'), foreground='#1DB954')
        self.chat_display.tag_configure('link', foreground='#00BFFF', underline=True)
        self.chat_display.tag_configure('list_item', lmargin1=20, lmargin2=20)

        # Pack chat display and scrollbar
        self.chat_display.pack(side='left', fill='both', expand=True)
        self.chat_scrollbar.pack(side='right', fill='y')

        self.bottom_frame = ttk.Frame(self.main_frame, style='TFrame')  # Use ttk for bottom frame
        self.bottom_frame.pack(side='bottom', fill='x', pady=10)

        self.input_field = tk.Text(self.bottom_frame, width=80, height=4, bg='#1A1A1A', fg='#FFFFFF', insertbackground='#FFFFFF', font=('Arial', 12), wrap='word')  # Multi-line input field with larger line height
        self.input_field.pack(side='left', fill='x', expand=True, padx=5)
        self.input_field.bind('<Return>', lambda event: self.send_message())  # Bind Enter to send message
        self.input_field.bind('<Control-Return>', lambda event: self.insert_newline())  # Bind Ctrl+Enter for new line
        self.input_field.focus_set()  # Set focus to input field by default

        self.send_button = ttk.Button(self.bottom_frame, text='Send', command=self.send_message, style='Primary.TButton')  # Styled send button
        self.send_button.pack(side='right', padx=5)
        
        self.queue = queue.Queue()  # For thread-safe communication

    def insert_newline(self):
        """Insert a new line in the input field"""
        self.input_field.insert(tk.INSERT, '\n')
        return 'break'  # Prevent default behavior

    def format_markdown_text(self, text):
        """Parse and format markdown text with tags"""
        lines = text.split('\n')
        formatted_lines = []

        for line in lines:
            # Headers
            if line.startswith('# '):
                formatted_lines.append(('header1', line[2:]))
            elif line.startswith('## '):
                formatted_lines.append(('header2', line[3:]))
            elif line.startswith('### '):
                formatted_lines.append(('header3', line[4:]))
            # List items
            elif line.strip().startswith('- ') or line.strip().startswith('* '):
                formatted_lines.append(('list_item', line.strip()[2:]))
            # Code blocks (basic detection)
            elif line.strip().startswith('```'):
                continue  # Skip code block markers for now
            else:
                formatted_lines.append(('normal', line))

        return formatted_lines

    def insert_formatted_text(self, text, prefix=""):
        """Insert text with markdown formatting"""
        self.chat_display.config(state='normal')

        if prefix:
            self.chat_display.insert(tk.END, f"{prefix}: ")

        # Process each line with formatting
        lines = text.split('\n')
        for line in lines:
            # Check for headers first
            if line.startswith('# '):
                self._insert_with_tag(line[2:], 'header1')
            elif line.startswith('## '):
                self._insert_with_tag(line[3:], 'header2')
            elif line.startswith('### '):
                self._insert_with_tag(line[4:], 'header3')
            elif line.strip().startswith('- ') or line.strip().startswith('* '):
                self._insert_with_tag(line.strip()[2:], 'list_item')
            else:
                self._insert_inline_formatted(line)

            self.chat_display.insert(tk.END, '\n')

        self.chat_display.config(state='disabled')

    def _insert_with_tag(self, text, tag):
        """Insert text with a specific tag applied"""
        start_pos = self.chat_display.index(tk.END)
        self._insert_inline_formatted(text)
        end_pos = self.chat_display.index(tk.END)
        self.chat_display.tag_add(tag, start_pos, end_pos)

    def _insert_inline_formatted(self, text):
        """Insert text with inline formatting applied"""
        # Process inline formatting by finding patterns and applying tags
        i = 0
        while i < len(text):
            # Check for **bold**
            if text[i:i+2] == '**' and '**' in text[i+2:]:
                # Find the closing **
                end_bold = text.find('**', i+2)
                if end_bold != -1:
                    # Insert text before bold
                    if i > 0:
                        self.chat_display.insert(tk.END, text[:i])

                    # Insert bold text with tag
                    bold_start = self.chat_display.index(tk.END)
                    self.chat_display.insert(tk.END, text[i+2:end_bold])
                    bold_end = self.chat_display.index(tk.END)
                    self.chat_display.tag_add('bold', bold_start, bold_end)

                    # Continue with remaining text
                    text = text[end_bold+2:]
                    i = 0
                    continue

            # Check for *italic*
            elif text[i] == '*' and '*' in text[i+1:]:
                end_italic = text.find('*', i+1)
                if end_italic != -1 and text[end_italic+1:end_italic+2] != '*':  # Not part of **
                    # Insert text before italic
                    if i > 0:
                        self.chat_display.insert(tk.END, text[:i])

                    # Insert italic text with tag
                    italic_start = self.chat_display.index(tk.END)
                    self.chat_display.insert(tk.END, text[i+1:end_italic])
                    italic_end = self.chat_display.index(tk.END)
                    self.chat_display.tag_add('italic', italic_start, italic_end)

                    # Continue with remaining text
                    text = text[end_italic+1:]
                    i = 0
                    continue

            # Check for `code`
            elif text[i] == '`':
                end_code = text.find('`', i+1)
                if end_code != -1:
                    # Insert text before code
                    if i > 0:
                        self.chat_display.insert(tk.END, text[:i])

                    # Insert code text with tag
                    code_start = self.chat_display.index(tk.END)
                    self.chat_display.insert(tk.END, text[i+1:end_code])
                    code_end = self.chat_display.index(tk.END)
                    self.chat_display.tag_add('code', code_start, code_end)

                    # Continue with remaining text
                    text = text[end_code+1:]
                    i = 0
                    continue

            i += 1

        # Insert any remaining text
        if text:
            self.chat_display.insert(tk.END, text)



    def clear_chat(self):
        self.chat_display.config(state='normal')
        self.chat_display.delete(1.0, tk.END)  # Clear the chat display
        self.chat_display.config(state='disabled')
        
    def show_help(self):
        self.chat_display.config(state='normal')
        self.chat_display.insert(tk.END, "Help: Type your message and press Enter to send or use the Send button. Press Ctrl+Enter for new lines in the input field. Use the scrollbar to navigate chat history.\n")
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)  # Scroll to end
    
    def send_message(self, event=None):
        user_message = self.input_field.get(1.0, tk.END).strip()  # Get text from Text widget and strip trailing whitespace
        if user_message:  # Only send if there's a message
            self.input_field.delete(1.0, tk.END)  # Clear input
            self.insert_formatted_text(user_message, "You")  # Use formatted text insertion
            self.chat_display.see(tk.END)  # Auto-scroll to bottom

            # Start a new thread for response processing
            threading.Thread(target=self.process_response, args=(user_message,)).start()
        return 'break'  # Prevent default behavior (new line)
    
    def process_response(self, user_message):
        try:
            response = self.agent.route_query(user_message)  # Use the correct method from the instantiated agent
            self.queue.put(response)  # Put response in queue
            self.root.after(0, self.display_response)  # Schedule UI update
        except Exception as e:
            self.queue.put(f"Error: {str(e)}")  # Handle errors gracefully
    
    def display_response(self):
        try:
            response = self.queue.get_nowait()
            self.last_bot_message = response  # Store the original markdown text
            self.insert_formatted_text(response, "Bot")  # Use formatted text insertion for bot responses
            self.chat_display.see(tk.END)  # Auto-scroll to bottom
            self.input_field.focus_set()  # Return focus to input field
        except queue.Empty:
            pass  # No response yet

    def save_last_message(self):
        try:
            if self.last_bot_message:
                # Save the original markdown-formatted message
                with open('Data/last_response.txt', 'w', encoding='utf-8') as f:
                    f.write(self.last_bot_message)
                messagebox.showinfo('Save Successful', 'Last message saved with markdown formatting!')
            else:
                messagebox.showwarning('No Bot Message', 'No bot message found to save!')
        except Exception as e:
            messagebox.showerror('Save Error', f'Failed to save: {str(e)}')

# Main function to run the GUI
def run_gui():
    root = tk.Tk()
    app = ChatbotGUI(root)
    root.mainloop()

# Entry point for gui.py
if __name__ == "__main__":
    run_gui()

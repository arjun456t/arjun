# main.py
import kivy
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.properties import ObjectProperty, BooleanProperty, NumericProperty
from kivy.core.window import Window
from kivy.metrics import dp # Density independent pixels for consistent UI size

# For asynchronous HTTP requests for the chatbot
from kivy.network.urlrequest import UrlRequest
import json

# Import Kivy graphics instructions
from kivy.graphics import Color, Rectangle, RoundedRectangle # ADDED THIS LINE


# Ensure consistent UI size across different densities
Window.size = (dp(375), dp(667)) # Typical phone portrait size (approx. iPhone SE)

# Define a base screen with common styling and a navigation bar
class BaseScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Main vertical layout for the screen
        self.root_layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        self.add_widget(self.root_layout)

        # Header for screen title
        header_label = Label(text=f'[b]{self.name.replace("_", " ").title()}[/b]',
                             font_size='24sp', size_hint_y=None, height=dp(40),
                             markup=True, color=(0.8, 0.9, 1, 1)) # Teal-ish color
        self.root_layout.add_widget(header_label)

        # Content area (sub-layout that specific screens will populate)
        self.content_layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        self.root_layout.add_widget(self.content_layout) # Add content layout to root layout

        # Navigation Bar at the bottom
        nav_bar = BoxLayout(size_hint_y=None, height=dp(60), padding=dp(5), spacing=dp(5))
        nav_bar.background_color = (0.15, 0.15, 0.15, 1) # Darker background for nav bar
        nav_bar.canvas.before.add(Color(*nav_bar.background_color)) # MODIFIED THIS LINE
        nav_bar.canvas.before.add(Rectangle(pos=nav_bar.pos, size=nav_bar.size)) # MODIFIED THIS LINE
        nav_bar.bind(pos=nav_bar.canvas.before.children[-1].setter('pos'), size=nav_bar.canvas.before.children[-1].setter('size'))


        # Buttons for navigation
        home_btn = Button(text='Home', on_release=lambda x: self.manager.current = 'home',background_normal='', background_color=(0.3, 0.3, 0.3, 1))
        learn_btn = Button(text='Learn', on_release=lambda x: self.manager.current = 'learn',background_normal='', background_color=(0.3, 0.3, 0.3, 1))
        quiz_btn = Button(text='Quiz', on_release=lambda x: self.manager.current = 'quiz',background_normal='', background_color=(0.3, 0.3, 0.3, 1))
        chat_btn = Button(text='Chat', on_release=lambda x: self.manager.current = 'chatbot',background_normal='', background_color=(0.3, 0.3, 0.3, 1))

        nav_bar.add_widget(home_btn)
        nav_bar.add_widget(learn_btn)
        nav_bar.add_widget(quiz_btn)
        nav_bar.add_widget(chat_btn)

        self.root_layout.add_widget(nav_bar) # Add nav bar to the root layout

class TalkieApp(App):
    # Global state for managing extra time (conceptually)
    extra_time_granted = BooleanProperty(False)

    def build(self):
        self.sm = ScreenManager()

        # Home Screen# main.py
import kivy
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.properties import ObjectProperty, BooleanProperty, NumericProperty
from kivy.core.window import Window
from kivy.metrics import dp # Density independent pixels for consistent UI size

# For asynchronous HTTP requests for the chatbot
from kivy.network.urlrequest import UrlRequest
import json

# Import Kivy graphics instructions
from kivy.graphics import Color, Rectangle, RoundedRectangle # ADDED THIS LINE


# Ensure consistent UI size across different densities
Window.size = (dp(375), dp(667)) # Typical phone portrait size (approx. iPhone SE)

# Define a base screen with common styling and a navigation bar
class BaseScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Main vertical layout for the screen
        self.root_layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        self.add_widget(self.root_layout)

        # Header for screen title
        header_label = Label(text=f'[b]{self.name.replace("_", " ").title()}[/b]',
                             font_size='24sp', size_hint_y=None, height=dp(40),
                             markup=True, color=(0.8, 0.9, 1, 1)) # Teal-ish color
        self.root_layout.add_widget(header_label)

        # Content area (sub-layout that specific screens will populate)
        self.content_layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        self.root_layout.add_widget(self.content_layout) # Add content layout to root layout

        # Navigation Bar at the bottom
        nav_bar = BoxLayout(size_hint_y=None, height=dp(60), padding=dp(5), spacing=dp(5))
        nav_bar.background_color = (0.15, 0.15, 0.15, 1) # Darker background for nav bar
        nav_bar.canvas.before.add(Color(*nav_bar.background_color)) # MODIFIED THIS LINE
        nav_bar.canvas.before.add(Rectangle(pos=nav_bar.pos, size=nav_bar.size)) # MODIFIED THIS LINE
        nav_bar.bind(pos=nav_bar.canvas.before.children[-1].setter('pos'), size=nav_bar.canvas.before.children[-1].setter('size'))


        # Buttons for navigation
        home_btn = Button(text='Home', on_release=lambda x: self.manager.current = 'home',
                          background_normal='', background_color=(0.3, 0.3, 0.3, 1))
        learn_btn = Button(text='Learn', on_release=lambda x: self.manager.current = 'learn',
                           background_normal='', background_color=(0.3, 0.3, 0.3, 1))
        quiz_btn = Button(text='Quiz', on_release=lambda x: self.manager.current = 'quiz',
                          background_normal='', background_color=(0.3, 0.3, 0.3, 1))
        chat_btn = Button(text='Chat', on_release=lambda x: self.manager.current = 'chatbot',
                          background_normal='', background_color=(0.3, 0.3, 0.3, 1))

        nav_bar.add_widget(home_btn)
        nav_bar.add_widget(learn_btn)
        nav_bar.add_widget(quiz_btn)
        nav_bar.add_widget(chat_btn)

        self.root_layout.add_widget(nav_bar) # Add nav bar to the root layout

class TalkieApp(App):
    # Global state for managing extra time (conceptually)
    extra_time_granted = BooleanProperty(False)

    def build(self):
        self.sm = ScreenManager()

        # Home Screen
        home_screen = HomeScreen(name='home')
        self.sm.add_widget(home_screen)

        # Learning Session Screen
        learn_screen = LearningSessionScreen(name='learn')
        self.sm.add_widget(learn_screen)

        # Quiz Screen
        quiz_screen = QuizScreen(name='quiz')
        self.sm.add_widget(quiz_screen)

        # Chatbot Screen
        chatbot_screen = ChatbotScreen(name='chatbot')
        self.sm.add_widget(chatbot_screen)

        return self.sm

class HomeScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'home'
        # Adjust size_hint_y for the main description label to fit well
        self.content_layout.add_widget(Label(text="""
        [color=#7B68EE][b]Meet Talkie: Your AI Python Tutor[/b][/color]

        Welcome to Talkie, the revolutionary virtual assistant designed to make learning Python fun, interactive, and effective. Whether you're a complete beginner or looking to brush up your skills, Talkie provides a personalized learning experience tailored just for you.

        [b]Features:[/b]
        - [color=#66CDAA]Interactive Sessions:[/color] Dive into Python concepts with hands-on examples.
        - [color=#FFD700]Gamified Learning:[/color] Test your knowledge with quizzes.
        - [color=#4682B4]RC200 Chatbot:[/color] Get instant answers to your Python questions.
        """, markup=True, font_size='16sp', halign='center', valign='top',
        text_size=(Window.width - 2*dp(20), None), # Ensure text wraps within screen width
        size_hint_y=None, height=dp(250))) # Keep fixed height for this marketing text

        # Added buttons for direct navigation from home
        self.content_layout.add_widget(Button(text='Start Learning Now!',
                                      size_hint_y=None, height=dp(50),
                                      background_color=(0.5, 0.2, 0.7, 1), # Purple color
                                      on_release=lambda x: self.manager.current = 'learn'))

        self.content_layout.add_widget(Button(text='Take a Test',
                                      size_hint_y=None, height=dp(50),
                                      background_color=(0.2, 0.6, 0.8, 1), # Blue color
                                      on_release=lambda x: self.manager.current = 'quiz'))

        self.content_layout.add_widget(Button(text='RC200 Chat',
                                      size_hint_y=None, height=dp(50),
                                      background_color=(0.8, 0.7, 0.2, 1), # Yellow-ish color
                                      on_release=lambda x: self.manager.current = 'chatbot'))


class LearningSessionScreen(BaseScreen):
    python_topics = [
        {
            "title": "1. Introduction to Python",
            "description": "Python is a popular programming language. It was created by Guido van Rossum, and released in 1991. It is used for: web development (server-side), software development, mathematics, system scripting.",
            "codeExample": "print('Hello, Talkie!')"
        },
        {
            "title": "2. Variables and Data Types",
            "description": "Variables are containers for storing data values. Python has various data types including integers, floats, strings, booleans, lists, tuples, dictionaries, and sets.",
            "codeExample": "name = 'Talkie'\nage = 3\nprint(f'Name: {name}, Age: {age}')"
        },
        {
            "title": "3. Operators",
            "description": "Operators are used to perform operations on variables and values. Common types include arithmetic, assignment, comparison, logical, identity, membership, and bitwise operators.",
            "codeExample": "a = 10\nb = 3\nprint(f'Addition: {a + b}')"
        },
        {
            "title": "4. Control Flow (If/Else)",
            "description": "Control flow statements determine the order in which statements are executed. The `if` statement is used for conditional execution.",
            "codeExample": "score = 85\nif score >= 60:\n    print('Passed!')\nelse:\n    print('Failed.')"
        },
    ]

    bonus_topic = {
        "title": "Bonus Topic: Advanced Concepts (Unlocked!)",
        "description": "Congratulations! You've earned 'extra learning time' and unlocked this advanced topic. Here, we delve into concepts like decorators and generators.",
        "codeExample": "# Example: A simple decorator\ndef my_decorator(func):\n    def wrapper(*args, **kwargs):\n        # ... before func\n        func(*args, **kwargs)\n        # ... after func\n    return wrapper"
    }

    current_topic_index = NumericProperty(0)
    current_topic_label = ObjectProperty(None)
    current_description_label = ObjectProperty(None)
    current_code_label = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'learn'

        # Scrollable area for content
        scroll_view = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        content_box = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(10), padding=dp(5))
        # Important: Bind content_box height to its minimum_height for scrollability
        content_box.bind(minimum_height=content_box.setter('height'))

        self.current_topic_label = Label(text="", font_size='20sp', size_hint_y=None,
                                         markup=True, color=(0.4, 0.9, 0.7, 1)) # Teal
        # Set text_size and bind height for dynamic wrapping
        self.current_topic_label.bind(
            width=lambda instance, value: setattr(instance, 'text_size', (value, None)),
            texture_size=lambda instance, value: setattr(instance, 'height', value[1])
        )
        content_box.add_widget(self.current_topic_label)

        self.current_description_label = Label(text="", font_size='15sp', markup=True,
                                               size_hint_y=None, halign='left', valign='top',
                                               color=(0.8, 0.8, 0.8, 1))
        # Set text_size and bind height for dynamic wrapping
        self.current_description_label.bind(
            width=lambda instance, value: setattr(instance, 'text_size', (value, None)),
            texture_size=lambda instance, value: setattr(instance, 'height', value[1] + dp(10)) # Add some padding
        )
        content_box.add_widget(self.current_description_label)

        # Container for code example, dynamically sized
        code_label_container = BoxLayout(size_hint_y=None, padding=dp(5), spacing=dp(5))
        code_label_container.bind(minimum_height=code_label_container.setter('height'))

        code_label_container.add_widget(Label(text="[color=#00FF00][b]Code Example:[/b][/color]", markup=True,
                                               font_size='14sp', size_hint_x=None, width=dp(100),
                                               halign='left', valign='top', color=(0.8, 0.9, 1, 1)))

        self.current_code_label = Label(text="", font_size='14sp', markup=True,
                                        halign='left', valign='top', color=(0.6, 1, 0.6, 1)) # Green-ish
        # Set text_size and bind height for dynamic wrapping within its container's width
        self.current_code_label.bind(
            width=lambda instance, value: setattr(instance, 'text_size', (value, None)),
            texture_size=lambda instance, value: setattr(instance, 'height', value[1] + dp(10)) # Add padding
        )
        code_label_container.add_widget(self.current_code_label)
        content_box.add_widget(code_label_container)

        # Simulate Code Button
        simulate_btn = Button(text='Simulate Code', size_hint_y=None, height=dp(40),
                              background_color=(0.2, 0.5, 0.8, 1), # Blue
                              on_release=self.simulate_code)
        content_box.add_widget(simulate_btn)

        scroll_view.add_widget(content_box)
        self.content_layout.add_widget(scroll_view) # Add scroll view to content layout

        # Navigation Buttons
        nav_buttons_layout = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(10))
        self.prev_btn = Button(text='Previous', background_color=(0.5, 0.2, 0.7, 1), on_release=self.go_previous)
        self.next_btn = Button(text='Next', background_color=(0.2, 0.6, 0.8, 1), on_release=self.go_next)
        nav_buttons_layout.add_widget(self.prev_btn)
        nav_buttons_layout.add_widget(self.next_btn)
        self.content_layout.add_widget(nav_buttons_layout) # Add nav buttons to content layout

        self.update_content()
        self.bind(current_topic_index=self.on_current_topic_index_change)
        App.get_running_app().bind(extra_time_granted=self.on_extra_time_granted_change)

    def on_current_topic_index_change(self, instance, value):
        self.update_content()

    def on_extra_time_granted_change(self, instance, value):
        self.update_content() # Update content when extra time is granted

    def update_content(self):
        is_bonus_topic = self.current_topic_index == len(self.python_topics)
        if is_bonus_topic and App.get_running_app().extra_time_granted:
            topic = self.bonus_topic
        elif self.current_topic_index < len(self.python_topics):
            topic = self.python_topics[self.current_topic_index]
        else:
            topic = {"title": "End of Learning Path", "description": "You've covered all current topics. Take a test to unlock more!", "codeExample": ""}

        self.current_topic_label.text = topic["title"]
        self.current_description_label.text = topic["description"]
        self.current_code_label.text = topic["codeExample"]

        self.prev_btn.disabled = self.current_topic_index == 0
        if not App.get_running_app().extra_time_granted:
            self.next_btn.disabled = self.current_topic_index >= len(self.python_topics) - 1
        else:
            self.next_btn.disabled = self.current_topic_index >= len(self.python_topics)

        self.next_btn.text = 'Unlock Bonus Topic' if self.current_topic_index == len(self.python_topics) - 1 and App.get_running_app().extra_time_granted else 'Next'


    def go_next(self, instance):
        if self.current_topic_index < len(self.python_topics):
            self.current_topic_index += 1
        elif self.current_topic_index == len(self.python_topics) and App.get_running_app().extra_time_granted:
            # If at end of regular topics and extra time is granted, allow showing bonus
            self.current_topic_index += 1
        self.update_content()

    def go_previous(self, instance):
        if self.current_topic_index > 0:
            self.current_topic_index -= 1
        self.update_content()

    def simulate_code(self, instance):
        # In a real app, you'd run this code in a secure sandboxed environment
        # or show a predefined output. For Kivy, we'll use a popup/print.
        App.get_running_app().root.get_screen('chatbot').add_message(
            'bot', "Simulating code. In a real environment, the output would be displayed here or in a console."
        )
        self.manager.current = 'chatbot' # Go to chatbot to see message

class QuizScreen(BaseScreen):
    questions = [
        {
            "questionText": "Which keyword defines a function?",
            "options": ["func", "def", "function"],
            "correctAnswer": "def"
        },
        {
            "questionText": "Output of 'print(10 / 2)'?",
            "options": ["5", "5.0", "Error"],
            "correctAnswer": "5.0"
        },
        {
            "questionText": "How to create a list?",
            "options": ["myList = {}", "myList = []", "myList = ()"],
            "correctAnswer": "myList = []"
        },
    ]
    current_question_index = NumericProperty(0)
    score = NumericProperty(0)
    quiz_completed = BooleanProperty(False)
    selected_option_widget = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'quiz'

        self.question_label = Label(text="", font_size='18sp', size_hint_y=None,
                                    markup=True, halign='center', valign='center', color=(1, 0.7, 0.9, 1)) # Pink
        # Set text_size and bind height for dynamic wrapping
        self.question_label.bind(
            width=lambda instance, value: setattr(instance, 'text_size', (value, None)),
            texture_size=lambda instance, value: setattr(instance, 'height', value[1] + dp(20)) # Add padding
        )

        self.options_layout = GridLayout(cols=1, spacing=dp(10), size_hint_y=None)
        self.options_layout.bind(minimum_height=self.options_layout.setter('height'))

        self.feedback_label = Label(text="", font_size='16sp', size_hint_y=None,
                                    halign='center', valign='middle', markup=True)
        # Set text_size and bind height for dynamic wrapping
        self.feedback_label.bind(
            width=lambda instance, value: setattr(instance, 'text_size', (value, None)),
            texture_size=lambda instance, value: setattr(instance, 'height', value[1] + dp(10)) # Add padding
        )

        self.next_button = Button(text="Next Question", size_hint_y=None, height=dp(50),
                                  background_color=(0.2, 0.6, 0.8, 1), # Blue
                                  on_release=self.next_question, disabled=True)

        self.restart_button = Button(text="Retake Quiz", size_hint_y=None, height=dp(50),
                                     background_color=(0.5, 0.2, 0.7, 1), # Purple
                                     on_release=self.restart_quiz, disabled=True)

        self.content_layout.add_widget(self.question_label)
        self.content_layout.add_widget(self.options_layout)
        self.content_layout.add_widget(self.feedback_label)
        self.content_layout.add_widget(self.next_button)
        self.content_layout.add_widget(self.restart_button)

        self.bind(current_question_index=self.update_quiz_display)
        self.bind(quiz_completed=self.on_quiz_completed)

        self.restart_quiz() # Initialize quiz state

    def update_quiz_display(self, instance, value):
        self.options_layout.clear_widgets()
        if not self.quiz_completed and self.current_question_index < len(self.questions):
            question = self.questions[self.current_question_index]
            self.question_label.text = question["questionText"]
            for option in question["options"]:
                btn = Button(text=option, size_hint_y=None, height=dp(45),
                             background_color=(0.3, 0.3, 0.3, 1), # Dark gray
                             on_release=self.on_option_selected)
                self.options_layout.add_widget(btn)
            self.next_button.disabled = True
            self.feedback_label.text = ""
            self.restart_button.disabled = True
        elif self.quiz_completed:
            self.display_results()

    def on_option_selected(self, instance):
        if self.selected_option_widget:
            self.selected_option_widget.background_color = (0.3, 0.3, 0.3, 1) # Reset previous selected
        self.selected_option_widget = instance
        self.selected_option_widget.background_color = (0.2, 0.4, 0.6, 1) # Highlight selected

        current_q = self.questions[self.current_question_index]
        if instance.text == current_q["correctAnswer"]:
            self.feedback_label.text = "[color=#00FF00]Correct![/color]"
            # self.feedback_label.color = (0, 1, 0, 1) # Handled by markup
        else:
            self.feedback_label.text = f"[color=#FF0000]Incorrect. Correct: {current_q['correctAnswer']}[/color]"
            # self.feedback_label.color = (1, 0, 0, 1) # Handled by markup

        self.next_button.disabled = False
        for btn in self.options_layout.children:
            btn.disabled = True # Disable all options after selection

    def next_question(self, instance):
        current_q = self.questions[self.current_question_index]
        if self.selected_option_widget and self.selected_option_widget.text == current_q["correctAnswer"]:
            self.score += 1

        self.current_question_index += 1
        if self.current_question_index >= len(self.questions):
            self.quiz_completed = True
        else:
            self.selected_option_widget = None # Reset for next question
            self.update_quiz_display(None, None) # Update with new question
            for btn in self.options_layout.children:
                btn.disabled = False # Enable options for next question

    def on_quiz_completed(self, instance, value):
        if value:
            self.display_results()
        else: # Quiz restarted
            self.update_quiz_display(None, None)

    def display_results(self):
        self.question_label.text = f"[b]Quiz Completed![/b]\nYour score: {self.score} / {len(self.questions)}"
        self.feedback_label.text = ""
        self.next_button.disabled = True
        self.restart_button.disabled = False
        self.options_layout.clear_widgets() # Clear options

        if self.score >= len(self.questions) / 2:
            App.get_running_app().extra_time_granted = True
            self.feedback_label.text = "[color=#00FF00][b]Excellent! Extra Learning Time Unlocked! 🎉[/b][/color]"
        else:
            App.get_running_app().extra_time_granted = False
            self.feedback_label.text = "[color=#FFFF00][b]Keep practicing![/b][/color]"


    def restart_quiz(self, instance=None):
        self.current_question_index = 0
        self.score = 0
        self.quiz_completed = False
        self.selected_option_widget = None
        App.get_running_app().extra_time_granted = False
        self.update_quiz_display(None, None) # Initialize first question
        self.restart_button.disabled = True
        self.next_button.disabled = True # Disable next button until option is selected

class ChatbotScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'chatbot'

        self.message_container = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(5), padding=dp(5))
        self.message_container.bind(minimum_height=self.message_container.setter('height'))

        self.scroll_view = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        self.scroll_view.add_widget(self.message_container)
        self.content_layout.add_widget(self.scroll_view) # Add scroll view to content layout

        input_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        self.chat_input = TextInput(hint_text='Ask RC200 about Python...', multiline=False,
                                    foreground_color=(0.8, 0.8, 0.8, 1),
                                    background_color=(0.2, 0.2, 0.2, 1),
                                    cursor_color=(0.4, 0.9, 0.7, 1))
        self.chat_input.bind(on_text_validate=self.send_message_button_press) # Send on Enter
        self.send_btn = Button(text='Send', size_hint_x=None, width=dp(80),
                               background_color=(0.2, 0.7, 0.6, 1), # Teal
                               on_release=self.send_message_button_press)

        input_layout.add_widget(self.chat_input)
        input_layout.add_widget(self.send_btn)
        self.content_layout.add_widget(input_layout) # Add input layout to content layout

        # Initial bot message
        self.add_message('bot', "Hello! I'm RC200, your Python learning companion. Ask me anything about Python!")

    def add_message(self, sender, text):
        # Determine alignment and color based on sender
        halign_val = 'right' if sender == 'user' else 'left'
        bg_color = (0.2, 0.6, 0.8, 1) if sender == 'user' else (0.4, 0.4, 0.4, 1) # Blue for user, dark gray for bot
        text_color = (1, 1, 1, 1) if sender == 'user' else (0.9, 0.9, 0.9, 1) # White for user, slightly off-white for bot

        # Create a Label for the message text
        msg_label = Label(
            text=text,
            size_hint_x=None, # Will set width dynamically
            size_hint_y=None, # Will set height dynamically
            markup=True,
            halign=halign_val,
            valign='top',
            color=text_color,
            padding=(dp(10), dp(10))
        )
        # Manually set text_size for proper wrapping. Width should be based on a fraction of container width.
        # Max width of the label should be around 70% of the screen width to look like a bubble
        max_label_width = self.width * 0.7 - dp(20) # Screen width * fraction - padding
        msg_label.text_size = (max_label_width, None)
        msg_label.texture_update()
        msg_label.width = msg_label.texture_size[0] + dp(20) # Width + padding
        msg_label.height = max(dp(40), msg_label.texture_size[1] + dp(20)) # Min height and height + padding

        # Create a BoxLayout to apply background color and rounding
        msg_bubble = BoxLayout(size=(msg_label.width, msg_label.height), size_hint=(None,None))
        msg_bubble.background_color = bg_color
        msg_bubble.canvas.before.add(Color(*msg_bubble.background_color)) # MODIFIED THIS LINE
        msg_bubble.canvas.before.add(RoundedRectangle(pos=msg_bubble.pos, size=msg_bubble.size, radius=[dp(10)])) # MODIFIED THIS LINE
        msg_bubble.bind(pos=msg_bubble.canvas.before.children[-1].setter('pos'), size=msg_bubble.canvas.before.children[-1].setter('size'))
        msg_bubble.add_widget(msg_label)

        # Create a container BoxLayout to handle left/right alignment within message_container
        msg_alignment_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=msg_bubble.height)

        if sender == 'user':
            msg_alignment_box.add_widget(Label(size_hint_x=1)) # Flexible spacer on left
            msg_alignment_box.add_widget(msg_bubble)
        else:
            msg_alignment_box.add_widget(msg_bubble)
            msg_alignment_box.add_widget(Label(size_hint_x=1)) # Flexible spacer on right

        self.message_container.add_widget(msg_alignment_box)

        # Scroll to bottom after adding message (deferred to ensure widgets are rendered)
        self.scroll_view.scroll_y = 0.0 # Set to bottom

    def send_message_button_press(self, instance):
        self.send_message()

    def send_message(self):
        user_message = self.chat_input.text.strip()
        if not user_message:
            return

        self.add_message('user', user_message)
        self.chat_input.text = ''
        self.chat_input.disabled = True
        self.send_btn.disabled = True
        self.add_message('bot', '[i]RC200 is typing...[/i]') # Typing indicator with italic

        # Call Gemini API asynchronously
        prompt = f"As a friendly and helpful Python learning assistant, answer the following question about Python programming: {user_message}"
        chat_history = [{"role": "user", "parts": [{"text": prompt}]}]
        payload = {"contents": chat_history}
        api_key = "" # API key for Gemini will be provided by the environment

        request_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=${api_key}" # MODIFIED: Use $ for f-string in URL

        UrlRequest(
            url=request_url,
            req_body=json.dumps(payload),
            req_headers={'Content-Type': 'application/json'},
            on_success=self.on_response_success,
            on_failure=self.on_response_failure,
            on_error=self.on_response_error,
            timeout=10 # seconds
        )

    def on_response_success(self, request, result):
        # Remove the typing indicator (it should be the last message added by the bot)
        if self.message_container.children:
            # Check if the last message is the typing indicator
            last_msg_box = self.message_container.children[0] # Kivy adds to beginning
            if isinstance(last_msg_box, BoxLayout) and last_msg_box.children:
                # Assuming the label/button with text is the second child in the msg_alignment_box for bot
                # and it contains the 'typing' text
                # Iterate in reverse to find the last bot message correctly
                found_typing_indicator = False
                for i in range(len(last_msg_box.children) - 1, -1, -1):
                    child_widget = last_msg_box.children[i]
                    if hasattr(child_widget, 'children') and child_widget.children:
                        for grand_child in child_widget.children:
                            if isinstance(grand_child, Label) and '[i]RC200 is typing...[/i]' in grand_child.text:
                                self.message_container.remove_widget(last_msg_box)
                                found_typing_indicator = True
                                break
                    elif isinstance(child_widget, Label) and '[i]RC200 is typing...[/i]' in child_widget.text:
                         self.message_container.remove_widget(last_msg_box)
                         found_typing_indicator = True
                         break
                    if found_typing_indicator:
                        break
            # If not found immediately, check the content of the top-most label in the message_container
            if not found_typing_indicator and len(self.message_container.children) > 0:
                top_widget = self.message_container.children[0]
                if isinstance(top_widget, BoxLayout) and top_widget.children:
                    for child_of_top in top_widget.children:
                        if hasattr(child_of_top, 'children') and child_of_top.children:
                            for grand_child in child_of_top.children:
                                if isinstance(grand_child, Label) and '[i]RC200 is typing...[/i]' in grand_child.text:
                                    self.message_container.remove_widget(top_widget)
                                    found_typing_indicator = True
                                    break
                        elif isinstance(child_of_top, Label) and '[i]RC200 is typing...[/i]' in child_of_top.text:
                            self.message_container.remove_widget(top_widget)
                            found_typing_indicator = True
                            break


        bot_response_text = "Sorry, I couldn't get a response. Please try again."
        try:
            if result and 'candidates' in result and len(result['candidates']) > 0 and \
               'content' in result['candidates'][0] and 'parts' in result['candidates'][0]['content'] and \
               len(result['candidates'][0]['content']['parts']) > 0:
                bot_response_text = result['candidates'][0]['content']['parts'][0]['text']
        except Exception as e:
            print(f"Error parsing Gemini response: {e}")
            bot_response_text = "Error parsing response from Gemini. Please try again."

        self.add_message('bot', bot_response_text)
        self.chat_input.disabled = False
        self.send_btn.disabled = False

    def on_response_failure(self, request, result):
        # Remove the typing indicator (similar logic as success)
        if self.message_container.children:
            last_msg_box = self.message_container.children[0]
            if isinstance(last_msg_box, BoxLayout) and last_msg_box.children:
                found_typing_indicator = False
                for i in range(len(last_msg_box.children) - 1, -1, -1):
                    child_widget = last_msg_box.children[i]
                    if hasattr(child_widget, 'children') and child_widget.children:
                        for grand_child in child_widget.children:
                            if isinstance(grand_child, Label) and '[i]RC200 is typing...[/i]' in grand_child.text:
                                self.message_container.remove_widget(last_msg_box)
                                found_typing_indicator = True
                                break
                    elif isinstance(child_widget, Label) and '[i]RC200 is typing...[/i]' in child_widget.text:
                         self.message_container.remove_widget(last_msg_box)
                         found_typing_indicator = True
                         break
                    if found_typing_indicator:
                        break
            if not found_typing_indicator and len(self.message_container.children) > 0:
                top_widget = self.message_container.children[0]
                if isinstance(top_widget, BoxLayout) and top_widget.children:
                    for child_of_top in top_widget.children:
                        if hasattr(child_of_top, 'children') and child_of_top.children:
                            for grand_child in child_of_top.children:
                                if isinstance(grand_child, Label) and '[i]RC200 is typing...[/i]' in grand_child.text:
                                    self.message_container.remove_widget(top_widget)
                                    found_typing_indicator = True
                                    break
                        elif isinstance(child_of_top, Label) and '[i]RC200 is typing...[/i]' in child_of_top.text:
                            self.message_container.remove_widget(top_widget)
                            found_typing_indicator = True
                            break


        print(f"Gemini API request failed: {result}")
        self.add_message('bot', "Oops! Couldn't reach the AI. Please check your network or try again later.")
        self.chat_input.disabled = False
        self.send_btn.disabled = False

    def on_response_error(self, request, error):
        # Remove the typing indicator (similar logic as success)
        if self.message_container.children:
            last_msg_box = self.message_container.children[0]
            if isinstance(last_msg_box, BoxLayout) and last_msg_box.children:
                found_typing_indicator = False
                for i in range(len(last_msg_box.children) - 1, -1, -1):
                    child_widget = last_msg_box.children[i]
                    if hasattr(child_widget, 'children') and child_widget.children:
                        for grand_child in child_widget.children:
                            if isinstance(grand_child, Label) and '[i]RC200 is typing...[/i]' in grand_child.text:
                                self.message_container.remove_widget(last_msg_box)
                                found_typing_indicator = True
                                break
                    elif isinstance(child_widget, Label) and '[i]RC200 is typing...[/i]' in child_widget.text:
                         self.message_container.remove_widget(last_msg_box)
                         found_typing_indicator = True
                         break
                    if found_typing_indicator:
                        break
            if not found_typing_indicator and len(self.message_container.children) > 0:
                top_widget = self.message_container.children[0]
                if isinstance(top_widget, BoxLayout) and top_widget.children:
                    for child_of_top in top_widget.children:
                        if hasattr(child_of_top, 'children') and child_of_top.children:
                            for grand_child in child_of_top.children:
                                if isinstance(grand_child, Label) and '[i]RC200 is typing...[/i]' in grand_child.text:
                                    self.message_container.remove_widget(top_widget)
                                    found_typing_indicator = True
                                    break
                        elif isinstance(child_of_top, Label) and '[i]RC200 is typing...[/i]' in child_of_top.text:
                            self.message_container.remove_widget(top_widget)
                            found_typing_indicator = True
                            break

        print(f"Gemini API request error: {error}")
        self.add_message('bot', "An error occurred during the AI conversation. Please try again.")
        self.chat_input.disabled = False
        self.send_btn.disabled = False

# Run the app
if __name__ == '__main__':
    TalkieApp().run()


        home_screen = HomeScreen(name='home')
        self.sm.add_widget(home_screen)

        # Learning Session Screen
        learn_screen = LearningSessionScreen(name='learn')
        self.sm.add_widget(learn_screen)

        # Quiz Screen
        quiz_screen = QuizScreen(name='quiz')
        self.sm.add_widget(quiz_screen)

        # Chatbot Screen
        chatbot_screen = ChatbotScreen(name='chatbot')
        self.sm.add_widget(chatbot_screen)

        return self.sm

class HomeScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'home'
        # Adjust size_hint_y for the main description label to fit well
        self.content_layout.add_widget(Label(text="""
        [color=#7B68EE][b]Meet Talkie: Your AI Python Tutor[/b][/color]

        Welcome to Talkie, the revolutionary virtual assistant designed to make learning Python fun, interactive, and effective. Whether you're a complete beginner or looking to brush up your skills, Talkie provides a personalized learning experience tailored just for you.

        [b]Features:[/b]
        - [color=#66CDAA]Interactive Sessions:[/color] Dive into Python concepts with hands-on examples.
        - [color=#FFD700]Gamified Learning:[/color] Test your knowledge with quizzes.
        - [color=#4682B4]RC200 Chatbot:[/color] Get instant answers to your Python questions.
        """, markup=True, font_size='16sp', halign='center', valign='top',
        text_size=(Window.width - 2*dp(20), None), # Ensure text wraps within screen width
        size_hint_y=None, height=dp(250))) # Keep fixed height for this marketing text

        # Added buttons for direct navigation from home
        self.content_layout.add_widget(Button(text='Start Learning Now!',
                                      size_hint_y=None, height=dp(50),
                                      background_color=(0.5, 0.2, 0.7, 1), # Purple color
                                      on_release=lambda x: self.manager.current = 'learn'))

        self.content_layout.add_widget(Button(text='Take a Test',
                                      size_hint_y=None, height=dp(50),
                                      background_color=(0.2, 0.6, 0.8, 1), # Blue color
                                      on_release=lambda x: self.manager.current = 'quiz'))

        self.content_layout.add_widget(Button(text='RC200 Chat',
                                      size_hint_y=None, height=dp(50),
                                      background_color=(0.8, 0.7, 0.2, 1), # Yellow-ish color
                                      on_release=lambda x: self.manager.current = 'chatbot'))


class LearningSessionScreen(BaseScreen):
    python_topics = [
        {
            "title": "1. Introduction to Python",
            "description": "Python is a popular programming language. It was created by Guido van Rossum, and released in 1991. It is used for: web development (server-side), software development, mathematics, system scripting.",
            "codeExample": "print('Hello, Talkie!')"
        },
        {
            "title": "2. Variables and Data Types",
            "description": "Variables are containers for storing data values. Python has various data types including integers, floats, strings, booleans, lists, tuples, dictionaries, and sets.",
            "codeExample": "name = 'Talkie'\nage = 3\nprint(f'Name: {name}, Age: {age}')"
        },
        {
            "title": "3. Operators",
            "description": "Operators are used to perform operations on variables and values. Common types include arithmetic, assignment, comparison, logical, identity, membership, and bitwise operators.",
            "codeExample": "a = 10\nb = 3\nprint(f'Addition: {a + b}')"
        },
        {
            "title": "4. Control Flow (If/Else)",
            "description": "Control flow statements determine the order in which statements are executed. The `if` statement is used for conditional execution.",
            "codeExample": "score = 85\nif score >= 60:\n    print('Passed!')\nelse:\n    print('Failed.')"
        },
    ]

    bonus_topic = {
        "title": "Bonus Topic: Advanced Concepts (Unlocked!)",
        "description": "Congratulations! You've earned 'extra learning time' and unlocked this advanced topic. Here, we delve into concepts like decorators and generators.",
        "codeExample": "# Example: A simple decorator\ndef my_decorator(func):\n    def wrapper(*args, **kwargs):\n        # ... before func\n        func(*args, **kwargs)\n        # ... after func\n    return wrapper"
    }

    current_topic_index = NumericProperty(0)
    current_topic_label = ObjectProperty(None)
    current_description_label = ObjectProperty(None)
    current_code_label = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'learn'

        # Scrollable area for content
        scroll_view = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        content_box = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(10), padding=dp(5))
        # Important: Bind content_box height to its minimum_height for scrollability
        content_box.bind(minimum_height=content_box.setter('height'))

        self.current_topic_label = Label(text="", font_size='20sp', size_hint_y=None,
                                         markup=True, color=(0.4, 0.9, 0.7, 1)) # Teal
        # Set text_size and bind height for dynamic wrapping
        self.current_topic_label.bind(
            width=lambda instance, value: setattr(instance, 'text_size', (value, None)),
            texture_size=lambda instance, value: setattr(instance, 'height', value[1])
        )
        content_box.add_widget(self.current_topic_label)

        self.current_description_label = Label(text="", font_size='15sp', markup=True,
                                               size_hint_y=None, halign='left', valign='top',
                                               color=(0.8, 0.8, 0.8, 1))
        # Set text_size and bind height for dynamic wrapping
        self.current_description_label.bind(
            width=lambda instance, value: setattr(instance, 'text_size', (value, None)),
            texture_size=lambda instance, value: setattr(instance, 'height', value[1] + dp(10)) # Add some padding
        )
        content_box.add_widget(self.current_description_label)

        # Container for code example, dynamically sized
        code_label_container = BoxLayout(size_hint_y=None, padding=dp(5), spacing=dp(5))
        code_label_container.bind(minimum_height=code_label_container.setter('height'))

        code_label_container.add_widget(Label(text="[color=#00FF00][b]Code Example:[/b][/color]", markup=True,
                                               font_size='14sp', size_hint_x=None, width=dp(100),
                                               halign='left', valign='top', color=(0.8, 0.9, 1, 1)))

        self.current_code_label = Label(text="", font_size='14sp', markup=True,
                                        halign='left', valign='top', color=(0.6, 1, 0.6, 1)) # Green-ish
        # Set text_size and bind height for dynamic wrapping within its container's width
        self.current_code_label.bind(
            width=lambda instance, value: setattr(instance, 'text_size', (value, None)),
            texture_size=lambda instance, value: setattr(instance, 'height', value[1] + dp(10)) # Add padding
        )
        code_label_container.add_widget(self.current_code_label)
        content_box.add_widget(code_label_container)

        # Simulate Code Button
        simulate_btn = Button(text='Simulate Code', size_hint_y=None, height=dp(40),
                              background_color=(0.2, 0.5, 0.8, 1), # Blue
                              on_release=self.simulate_code)
        content_box.add_widget(simulate_btn)

        scroll_view.add_widget(content_box)
        self.content_layout.add_widget(scroll_view) # Add scroll view to content layout

        # Navigation Buttons
        nav_buttons_layout = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(10))
        self.prev_btn = Button(text='Previous', background_color=(0.5, 0.2, 0.7, 1), on_release=self.go_previous)
        self.next_btn = Button(text='Next', background_color=(0.2, 0.6, 0.8, 1), on_release=self.go_next)
        nav_buttons_layout.add_widget(self.prev_btn)
        nav_buttons_layout.add_widget(self.next_btn)
        self.content_layout.add_widget(nav_buttons_layout) # Add nav buttons to content layout

        self.update_content()
        self.bind(current_topic_index=self.on_current_topic_index_change)
        App.get_running_app().bind(extra_time_granted=self.on_extra_time_granted_change)

    def on_current_topic_index_change(self, instance, value):
        self.update_content()

    def on_extra_time_granted_change(self, instance, value):
        self.update_content() # Update content when extra time is granted

    def update_content(self):
        is_bonus_topic = self.current_topic_index == len(self.python_topics)
        if is_bonus_topic and App.get_running_app().extra_time_granted:
            topic = self.bonus_topic
        elif self.current_topic_index < len(self.python_topics):
            topic = self.python_topics[self.current_topic_index]
        else:
            topic = {"title": "End of Learning Path", "description": "You've covered all current topics. Take a test to unlock more!", "codeExample": ""}

        self.current_topic_label.text = topic["title"]
        self.current_description_label.text = topic["description"]
        self.current_code_label.text = topic["codeExample"]

        self.prev_btn.disabled = self.current_topic_index == 0
        if not App.get_running_app().extra_time_granted:
            self.next_btn.disabled = self.current_topic_index >= len(self.python_topics) - 1
        else:
            self.next_btn.disabled = self.current_topic_index >= len(self.python_topics)

        self.next_btn.text = 'Unlock Bonus Topic' if self.current_topic_index == len(self.python_topics) - 1 and App.get_running_app().extra_time_granted else 'Next'


    def go_next(self, instance):
        if self.current_topic_index < len(self.python_topics):
            self.current_topic_index += 1
        elif self.current_topic_index == len(self.python_topics) and App.get_running_app().extra_time_granted:
            # If at end of regular topics and extra time is granted, allow showing bonus
            self.current_topic_index += 1
        self.update_content()

    def go_previous(self, instance):
        if self.current_topic_index > 0:
            self.current_topic_index -= 1
        self.update_content()

    def simulate_code(self, instance):
        # In a real app, you'd run this code in a secure sandboxed environment
        # or show a predefined output. For Kivy, we'll use a popup/print.
        App.get_running_app().root.get_screen('chatbot').add_message(
            'bot', "Simulating code. In a real environment, the output would be displayed here or in a console."
        )
        self.manager.current = 'chatbot' # Go to chatbot to see message

class QuizScreen(BaseScreen):
    questions = [
        {
            "questionText": "Which keyword defines a function?",
            "options": ["func", "def", "function"],
            "correctAnswer": "def"
        },
        {
            "questionText": "Output of 'print(10 / 2)'?",
            "options": ["5", "5.0", "Error"],
            "correctAnswer": "5.0"
        },
        {
            "questionText": "How to create a list?",
            "options": ["myList = {}", "myList = []", "myList = ()"],
            "correctAnswer": "myList = []"
        },
    ]
    current_question_index = NumericProperty(0)
    score = NumericProperty(0)
    quiz_completed = BooleanProperty(False)
    selected_option_widget = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'quiz'

        self.question_label = Label(text="", font_size='18sp', size_hint_y=None,
                                    markup=True, halign='center', valign='center', color=(1, 0.7, 0.9, 1)) # Pink
        # Set text_size and bind height for dynamic wrapping
        self.question_label.bind(
            width=lambda instance, value: setattr(instance, 'text_size', (value, None)),
            texture_size=lambda instance, value: setattr(instance, 'height', value[1] + dp(20)) # Add padding
        )

        self.options_layout = GridLayout(cols=1, spacing=dp(10), size_hint_y=None)
        self.options_layout.bind(minimum_height=self.options_layout.setter('height'))

        self.feedback_label = Label(text="", font_size='16sp', size_hint_y=None,
                                    halign='center', valign='middle', markup=True)
        # Set text_size and bind height for dynamic wrapping
        self.feedback_label.bind(
            width=lambda instance, value: setattr(instance, 'text_size', (value, None)),
            texture_size=lambda instance, value: setattr(instance, 'height', value[1] + dp(10)) # Add padding
        )

        self.next_button = Button(text="Next Question", size_hint_y=None, height=dp(50),
                                  background_color=(0.2, 0.6, 0.8, 1), # Blue
                                  on_release=self.next_question, disabled=True)

        self.restart_button = Button(text="Retake Quiz", size_hint_y=None, height=dp(50),
                                     background_color=(0.5, 0.2, 0.7, 1), # Purple
                                     on_release=self.restart_quiz, disabled=True)

        self.content_layout.add_widget(self.question_label)
        self.content_layout.add_widget(self.options_layout)
        self.content_layout.add_widget(self.feedback_label)
        self.content_layout.add_widget(self.next_button)
        self.content_layout.add_widget(self.restart_button)

        self.bind(current_question_index=self.update_quiz_display)
        self.bind(quiz_completed=self.on_quiz_completed)

        self.restart_quiz() # Initialize quiz state

    def update_quiz_display(self, instance, value):
        self.options_layout.clear_widgets()
        if not self.quiz_completed and self.current_question_index < len(self.questions):
            question = self.questions[self.current_question_index]
            self.question_label.text = question["questionText"]
            for option in question["options"]:
                btn = Button(text=option, size_hint_y=None, height=dp(45),
                             background_color=(0.3, 0.3, 0.3, 1), # Dark gray
                             on_release=self.on_option_selected)
                self.options_layout.add_widget(btn)
            self.next_button.disabled = True
            self.feedback_label.text = ""
            self.restart_button.disabled = True
        elif self.quiz_completed:
            self.display_results()

    def on_option_selected(self, instance):
        if self.selected_option_widget:
            self.selected_option_widget.background_color = (0.3, 0.3, 0.3, 1) # Reset previous selected
        self.selected_option_widget = instance
        self.selected_option_widget.background_color = (0.2, 0.4, 0.6, 1) # Highlight selected

        current_q = self.questions[self.current_question_index]
        if instance.text == current_q["correctAnswer"]:
            self.feedback_label.text = "[color=#00FF00]Correct![/color]"
            # self.feedback_label.color = (0, 1, 0, 1) # Handled by markup
        else:
            self.feedback_label.text = f"[color=#FF0000]Incorrect. Correct: {current_q['correctAnswer']}[/color]"
            # self.feedback_label.color = (1, 0, 0, 1) # Handled by markup

        self.next_button.disabled = False
        for btn in self.options_layout.children:
            btn.disabled = True # Disable all options after selection

    def next_question(self, instance):
        current_q = self.questions[self.current_question_index]
        if self.selected_option_widget and self.selected_option_widget.text == current_q["correctAnswer"]:
            self.score += 1

        self.current_question_index += 1
        if self.current_question_index >= len(self.questions):
            self.quiz_completed = True
        else:
            self.selected_option_widget = None # Reset for next question
            self.update_quiz_display(None, None) # Update with new question
            for btn in self.options_layout.children:
                btn.disabled = False # Enable options for next question

    def on_quiz_completed(self, instance, value):
        if value:
            self.display_results()
        else: # Quiz restarted
            self.update_quiz_display(None, None)

    def display_results(self):
        self.question_label.text = f"[b]Quiz Completed![/b]\nYour score: {self.score} / {len(self.questions)}"
        self.feedback_label.text = ""
        self.next_button.disabled = True
        self.restart_button.disabled = False
        self.options_layout.clear_widgets() # Clear options

        if self.score >= len(self.questions) / 2:
            App.get_running_app().extra_time_granted = True
            self.feedback_label.text = "[color=#00FF00][b]Excellent! Extra Learning Time Unlocked! 🎉[/b][/color]"
        else:
            App.get_running_app().extra_time_granted = False
            self.feedback_label.text = "[color=#FFFF00][b]Keep practicing![/b][/color]"


    def restart_quiz(self, instance=None):
        self.current_question_index = 0
        self.score = 0
        self.quiz_completed = False
        self.selected_option_widget = None
        App.get_running_app().extra_time_granted = False
        self.update_quiz_display(None, None) # Initialize first question
        self.restart_button.disabled = True
        self.next_button.disabled = True # Disable next button until option is selected

class ChatbotScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'chatbot'

        self.message_container = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(5), padding=dp(5))
        self.message_container.bind(minimum_height=self.message_container.setter('height'))

        self.scroll_view = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        self.scroll_view.add_widget(self.message_container)
        self.content_layout.add_widget(self.scroll_view) # Add scroll view to content layout

        input_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        self.chat_input = TextInput(hint_text='Ask RC200 about Python...', multiline=False,
                                    foreground_color=(0.8, 0.8, 0.8, 1),
                                    background_color=(0.2, 0.2, 0.2, 1),
                                    cursor_color=(0.4, 0.9, 0.7, 1))
        self.chat_input.bind(on_text_validate=self.send_message_button_press) # Send on Enter
        self.send_btn = Button(text='Send', size_hint_x=None, width=dp(80),
                               background_color=(0.2, 0.7, 0.6, 1), # Teal
                               on_release=self.send_message_button_press)

        input_layout.add_widget(self.chat_input)
        input_layout.add_widget(self.send_btn)
        self.content_layout.add_widget(input_layout) # Add input layout to content layout

        # Initial bot message
        self.add_message('bot', "Hello! I'm RC200, your Python learning companion. Ask me anything about Python!")

    def add_message(self, sender, text):
        # Determine alignment and color based on sender
        halign_val = 'right' if sender == 'user' else 'left'
        bg_color = (0.2, 0.6, 0.8, 1) if sender == 'user' else (0.4, 0.4, 0.4, 1) # Blue for user, dark gray for bot
        text_color = (1, 1, 1, 1) if sender == 'user' else (0.9, 0.9, 0.9, 1) # White for user, slightly off-white for bot

        # Create a Label for the message text
        msg_label = Label(
            text=text,
            size_hint_x=None, # Will set width dynamically
            size_hint_y=None, # Will set height dynamically
            markup=True,
            halign=halign_val,
            valign='top',
            color=text_color,
            padding=(dp(10), dp(10))
        )
        # Manually set text_size for proper wrapping. Width should be based on a fraction of container width.
        # Max width of the label should be around 70% of the screen width to look like a bubble
        max_label_width = self.width * 0.7 - dp(20) # Screen width * fraction - padding
        msg_label.text_size = (max_label_width, None)
        msg_label.texture_update()
        msg_label.width = msg_label.texture_size[0] + dp(20) # Width + padding
        msg_label.height = max(dp(40), msg_label.texture_size[1] + dp(20)) # Min height and height + padding

        # Create a BoxLayout to apply background color and rounding
        msg_bubble = BoxLayout(size=(msg_label.width, msg_label.height), size_hint=(None,None))
        msg_bubble.background_color = bg_color
        msg_bubble.canvas.before.add(Color(*msg_bubble.background_color)) # MODIFIED THIS LINE
        msg_bubble.canvas.before.add(RoundedRectangle(pos=msg_bubble.pos, size=msg_bubble.size, radius=[dp(10)])) # MODIFIED THIS LINE
        msg_bubble.bind(pos=msg_bubble.canvas.before.children[-1].setter('pos'), size=msg_bubble.canvas.before.children[-1].setter('size'))
        msg_bubble.add_widget(msg_label)

        # Create a container BoxLayout to handle left/right alignment within message_container
        msg_alignment_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=msg_bubble.height)

        if sender == 'user':
            msg_alignment_box.add_widget(Label(size_hint_x=1)) # Flexible spacer on left
            msg_alignment_box.add_widget(msg_bubble)
        else:
            msg_alignment_box.add_widget(msg_bubble)
            msg_alignment_box.add_widget(Label(size_hint_x=1)) # Flexible spacer on right

        self.message_container.add_widget(msg_alignment_box)

        # Scroll to bottom after adding message (deferred to ensure widgets are rendered)
        self.scroll_view.scroll_y = 0.0 # Set to bottom

    def send_message_button_press(self, instance):
        self.send_message()

    def send_message(self):
        user_message = self.chat_input.text.strip()
        if not user_message:
            return

        self.add_message('user', user_message)
        self.chat_input.text = ''
        self.chat_input.disabled = True
        self.send_btn.disabled = True
        self.add_message('bot', '[i]RC200 is typing...[/i]') # Typing indicator with italic

        # Call Gemini API asynchronously
        prompt = f"As a friendly and helpful Python learning assistant, answer the following question about Python programming: {user_message}"
        chat_history = [{"role": "user", "parts": [{"text": prompt}]}]
        payload = {"contents": chat_history}
        api_key = "" # API key for Gemini will be provided by the environment

        request_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=${api_key}" # MODIFIED: Use $ for f-string in URL

        UrlRequest(
            url=request_url,
            req_body=json.dumps(payload),
            req_headers={'Content-Type': 'application/json'},
            on_success=self.on_response_success,
            on_failure=self.on_response_failure,
            on_error=self.on_response_error,
            timeout=10 # seconds
        )

    def on_response_success(self, request, result):
        # Remove the typing indicator (it should be the last message added by the bot)
        if self.message_container.children:
            # Check if the last message is the typing indicator
            last_msg_box = self.message_container.children[0] # Kivy adds to beginning
            if isinstance(last_msg_box, BoxLayout) and last_msg_box.children:
                # Assuming the label/button with text is the second child in the msg_alignment_box for bot
                # and it contains the 'typing' text
                # Iterate in reverse to find the last bot message correctly
                found_typing_indicator = False
                for i in range(len(last_msg_box.children) - 1, -1, -1):
                    child_widget = last_msg_box.children[i]
                    if hasattr(child_widget, 'children') and child_widget.children:
                        for grand_child in child_widget.children:
                            if isinstance(grand_child, Label) and '[i]RC200 is typing...[/i]' in grand_child.text:
                                self.message_container.remove_widget(last_msg_box)
                                found_typing_indicator = True
                                break
                    elif isinstance(child_widget, Label) and '[i]RC200 is typing...[/i]' in child_widget.text:
                         self.message_container.remove_widget(last_msg_box)
                         found_typing_indicator = True
                         break
                    if found_typing_indicator:
                        break
            # If not found immediately, check the content of the top-most label in the message_container
            if not found_typing_indicator and len(self.message_container.children) > 0:
                top_widget = self.message_container.children[0]
                if isinstance(top_widget, BoxLayout) and top_widget.children:
                    for child_of_top in top_widget.children:
                        if hasattr(child_of_top, 'children') and child_of_top.children:
                            for grand_child in child_of_top.children:
                                if isinstance(grand_child, Label) and '[i]RC200 is typing...[/i]' in grand_child.text:
                                    self.message_container.remove_widget(top_widget)
                                    found_typing_indicator = True
                                    break
                        elif isinstance(child_of_top, Label) and '[i]RC200 is typing...[/i]' in child_of_top.text:
                            self.message_container.remove_widget(top_widget)
                            found_typing_indicator = True
                            break


        bot_response_text = "Sorry, I couldn't get a response. Please try again."
        try:
            if result and 'candidates' in result and len(result['candidates']) > 0 and \
               'content' in result['candidates'][0] and 'parts' in result['candidates'][0]['content'] and \
               len(result['candidates'][0]['content']['parts']) > 0:
                bot_response_text = result['candidates'][0]['content']['parts'][0]['text']
        except Exception as e:
            print(f"Error parsing Gemini response: {e}")
            bot_response_text = "Error parsing response from Gemini. Please try again."

        self.add_message('bot', bot_response_text)
        self.chat_input.disabled = False
        self.send_btn.disabled = False

    def on_response_failure(self, request, result):
        # Remove the typing indicator (similar logic as success)
        if self.message_container.children:
            last_msg_box = self.message_container.children[0]
            if isinstance(last_msg_box, BoxLayout) and last_msg_box.children:
                found_typing_indicator = False
                for i in range(len(last_msg_box.children) - 1, -1, -1):
                    child_widget = last_msg_box.children[i]
                    if hasattr(child_widget, 'children') and child_widget.children:
                        for grand_child in child_widget.children:
                            if isinstance(grand_child, Label) and '[i]RC200 is typing...[/i]' in grand_child.text:
                                self.message_container.remove_widget(last_msg_box)
                                found_typing_indicator = True
                                break
                    elif isinstance(child_widget, Label) and '[i]RC200 is typing...[/i]' in child_widget.text:
                         self.message_container.remove_widget(last_msg_box)
                         found_typing_indicator = True
                         break
                    if found_typing_indicator:
                        break
            if not found_typing_indicator and len(self.message_container.children) > 0:
                top_widget = self.message_container.children[0]
                if isinstance(top_widget, BoxLayout) and top_widget.children:
                    for child_of_top in top_widget.children:
                        if hasattr(child_of_top, 'children') and child_of_top.children:
                            for grand_child in child_of_top.children:
                                if isinstance(grand_child, Label) and '[i]RC200 is typing...[/i]' in grand_child.text:
                                    self.message_container.remove_widget(top_widget)
                                    found_typing_indicator = True
                                    break
                        elif isinstance(child_of_top, Label) and '[i]RC200 is typing...[/i]' in child_of_top.text:
                            self.message_container.remove_widget(top_widget)
                            found_typing_indicator = True
                            break


        print(f"Gemini API request failed: {result}")
        self.add_message('bot', "Oops! Couldn't reach the AI. Please check your network or try again later.")
        self.chat_input.disabled = False
        self.send_btn.disabled = False

    def on_response_error(self, request, error):
        # Remove the typing indicator (similar logic as success)
        if self.message_container.children:
            last_msg_box = self.message_container.children[0]
            if isinstance(last_msg_box, BoxLayout) and last_msg_box.children:
                found_typing_indicator = False
                for i in range(len(last_msg_box.children) - 1, -1, -1):
                    child_widget = last_msg_box.children[i]
                    if hasattr(child_widget, 'children') and child_widget.children:
                        for grand_child in child_widget.children:
                            if isinstance(grand_child, Label) and '[i]RC200 is typing...[/i]' in grand_child.text:
                                self.message_container.remove_widget(last_msg_box)
                                found_typing_indicator = True
                                break
                    elif isinstance(child_widget, Label) and '[i]RC200 is typing...[/i]' in child_widget.text:
                         self.message_container.remove_widget(last_msg_box)
                         found_typing_indicator = True
                         break
                    if found_typing_indicator:
                        break
            if not found_typing_indicator and len(self.message_container.children) > 0:
                top_widget = self.message_container.children[0]
                if isinstance(top_widget, BoxLayout) and top_widget.children:
                    for child_of_top in top_widget.children:
                        if hasattr(child_of_top, 'children') and child_of_top.children:
                            for grand_child in child_of_top.children:
                                if isinstance(grand_child, Label) and '[i]RC200 is typing...[/i]' in grand_child.text:
                                    self.message_container.remove_widget(top_widget)
                                    found_typing_indicator = True
                                    break
                        elif isinstance(child_of_top, Label) and '[i]RC200 is typing...[/i]' in child_of_top.text:
                            self.message_container.remove_widget(top_widget)
                            found_typing_indicator = True
                            break

        print(f"Gemini API request error: {error}")
        self.add_message('bot', "An error occurred during the AI conversation. Please try again.")
        self.chat_input.disabled = False
        self.send_btn.disabled = False

# Run the app
if __name__ == '__main__':
    TalkieApp().run()

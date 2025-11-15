class Tokenizer:
    def __init__(self, command_text):
        self.command_text = command_text
        self.command = None
        self.tokens = []


    def tokenize(self):
        tokens = []
        is_bracket_open = False
        token = ''
        for symbol in self.command_text:
            if is_bracket_open:
                if symbol == "'" or symbol == '"':
                    is_bracket_open = False
                else:
                    token += symbol
            else:
                if symbol == "'" or symbol == '"':
                    is_bracket_open = True
                elif symbol == " ":
                    if token:
                        tokens.append(token)
                        token = ''
                else:
                    token += symbol
        if token:
            tokens.append(token)
        if is_bracket_open:
            raise ValueError("Brackets are not closed")
        if len(tokens) == 0:
            raise ValueError("Empty command")
        self.command = tokens[0]
        self.tokens = tokens[1:]

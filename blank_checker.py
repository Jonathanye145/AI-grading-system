import ast
import astunparse

class BlankFinder(ast.NodeVisitor):
    def __init__(self):
        self.blank_positions = []

    def visit_Name(self, node):
        if node.id == '____':
            self.blank_positions.append(node)

def find_blanks(tree):
    finder = BlankFinder()
    finder.visit(tree)
    return finder.blank_positions

def check_blanks(template_code, sample_code):
    template_tree = ast.parse(template_code)
    sample_tree = ast.parse(sample_code)
    blanks = find_blanks(template_tree)
    replacements = []
    for blank in blanks:
        parent = blank.parent
        if isinstance(parent, ast.Expr):
            replacements.append(astunparse.unparse(parent.value))
        else:
            replacements.append(astunparse.unparse(parent))
    return [replacement.strip() for replacement in replacements]
import difflib

class DiffGenerator:
    @staticmethod
    def generate_diff(text1: str, text2: str) -> str:
        """
        Generates a unified diff between two strings.
        """
        diff = difflib.unified_diff(
            text1.splitlines(),
            text2.splitlines(),
            fromfile='Original',
            tofile='Modified',
            lineterm=''
        )
        return '\n'.join(list(diff))

    @staticmethod
    def generate_html_diff(text1: str, text2: str) -> str:
        """
        Generates an HTML diff.
        """
        differ = difflib.HtmlDiff()
        return differ.make_file(text1.splitlines(), text2.splitlines())

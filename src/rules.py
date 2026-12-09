from chonkie import (
    RecursiveRules,
    RecursiveLevel
)

py_rules = RecursiveRules(
    levels=[
        RecursiveLevel(delimiters=[
            "\nclass ", "\ndef ", "\nasync def "], include_delim="next"),
        RecursiveLevel(delimiters=[
            "\n    def ", "\n    async def "], include_delim="next"),
        RecursiveLevel(delimiters=["\n\n"]),
        RecursiveLevel(delimiters=["\n"]),
        RecursiveLevel(whitespace=True),
    ]
)

md_rules = RecursiveRules(
    levels=[
        RecursiveLevel(
            delimiters=[
                "\n# ", "\n## ", "\n### ",
                "\n#### ", "\n##### ", "\n###### "
            ],
            include_delim="next"
        ),
        RecursiveLevel(delimiters=["\n\n"]),
        RecursiveLevel(delimiters=["\n"]),
        RecursiveLevel(
            delimiters=[". ", "! ", "? "],
            include_delim="prev"
        ),
        RecursiveLevel(whitespace=True),
    ]
)

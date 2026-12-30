from app.ai_engine.skills import extract, related


def test_boundaries():
    assert extract("C++, C#, .NET, Node.js, JS, React.js, ReactJS, NLP, ML") == {
        "C++", "C#", ".NET", "Node.js", "JavaScript", "React",
        "Natural Language Processing", "Machine Learning"}
    assert extract("JavaScript MySQL GitHub") == {"JavaScript", "MySQL", "GitHub"}
    assert not extract("reaction go big C+++ nodejs2 HTMLish")
    assert extract("communication skills and teamwork") == {"Communication", "Teamwork"}
    assert related({"React"}, {"Angular"}) == {"React": ["Angular"]}

from job_radar.models import Job
from job_radar.scoring import Profile, score_job
from job_radar.text import contains_term, normalize

PROFILE = Profile.from_dict({
    "english_level": "B2",
    "target_roles": ["backend", "qa"],
    "skills": [{"name": "Python", "level": "strong"}, {"name": "Node.js", "level": "medium"},
               {"name": "Postman", "level": "strong"}],
})


def job(title, desc):
    return Job(source="t", id="1", title=title, company="c", url="u", description=desc)


def test_word_boundaries():
    t = normalize("Buscamos JavaScript y MySQL, C# y .NET")
    assert not contains_term(t, "java")
    assert not contains_term(t, "sql")
    assert contains_term(t, "c#")
    assert contains_term(t, ".net")


def test_full_match_with_role_scores_high():
    j = score_job(job("Backend Developer", "Python, Node.js y Postman"), PROFILE)
    assert j.score == 94  # Node.js is medium level: 0.7 * (1+0.75+1)/3 + 0.3
    assert set(j.matched_skills) == {"Python", "Node.js", "Postman"}
    assert j.missing_skills == []


def test_missing_skills_are_reported():
    j = score_job(job("Data Engineer", "Python, AWS y Kafka"), PROFILE)
    assert j.matched_skills == ["Python"]
    assert set(j.missing_skills) == {"AWS", "Kafka"}
    assert j.score == round(100 * 0.7 * (1 / 3))


def test_no_tech_no_role_is_zero():
    assert score_job(job("Vendedor", "Atención al cliente"), PROFILE).score == 0

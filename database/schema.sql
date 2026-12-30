CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL,
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> 70afe2f6ddd3

CREATE TABLE users (
    email VARCHAR(254) NOT NULL,
    name VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    version INTEGER NOT NULL,
    id INTEGER NOT NULL AUTO_INCREMENT,
    created_at DATETIME NOT NULL DEFAULT (now()),
    PRIMARY KEY (id),
    UNIQUE (email)
);

CREATE TABLE resumes (
    user_id INTEGER NOT NULL,
    filename VARCHAR(180) NOT NULL,
    text MEDIUMTEXT NOT NULL,
    info JSON NOT NULL,
    id INTEGER NOT NULL AUTO_INCREMENT,
    created_at DATETIME NOT NULL DEFAULT (now()),
    PRIMARY KEY (id),
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX ix_resumes_user_id ON resumes (user_id);

CREATE TABLE extracted_skills (
    resume_id INTEGER NOT NULL,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(64) NOT NULL,
    id INTEGER NOT NULL AUTO_INCREMENT,
    created_at DATETIME NOT NULL DEFAULT (now()),
    PRIMARY KEY (id),
    FOREIGN KEY(resume_id) REFERENCES resumes (id) ON DELETE CASCADE,
    CONSTRAINT uq_resume_skill UNIQUE (resume_id, name)
);

CREATE INDEX ix_extracted_skills_resume_id ON extracted_skills (resume_id);

CREATE TABLE job_descriptions (
    user_id INTEGER NOT NULL,
    resume_id INTEGER NOT NULL,
    title VARCHAR(150) NOT NULL,
    company VARCHAR(150) NOT NULL,
    description MEDIUMTEXT NOT NULL,
    requirements JSON NOT NULL,
    id INTEGER NOT NULL AUTO_INCREMENT,
    created_at DATETIME NOT NULL DEFAULT (now()),
    PRIMARY KEY (id),
    FOREIGN KEY(resume_id) REFERENCES resumes (id) ON DELETE CASCADE,
    FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX ix_job_descriptions_resume_id ON job_descriptions (resume_id);

CREATE INDEX ix_job_descriptions_user_id ON job_descriptions (user_id);

CREATE TABLE analyses (
    job_id INTEGER NOT NULL,
    score FLOAT NOT NULL,
    scores JSON NOT NULL,
    keywords JSON NOT NULL,
    explanation VARCHAR(512) NOT NULL,
    id INTEGER NOT NULL AUTO_INCREMENT,
    created_at DATETIME NOT NULL DEFAULT (now()),
    PRIMARY KEY (id),
    CONSTRAINT valid_score CHECK (score >= 0 AND score <= 100),
    FOREIGN KEY(job_id) REFERENCES job_descriptions (id) ON DELETE CASCADE,
    CONSTRAINT uq_report_job UNIQUE (job_id)
);

CREATE INDEX ix_analyses_job_id ON analyses (job_id);

CREATE TABLE recommendations (
    analysis_id INTEGER NOT NULL,
    position INTEGER NOT NULL,
    text TEXT NOT NULL,
    url VARCHAR(512),
    id INTEGER NOT NULL AUTO_INCREMENT,
    created_at DATETIME NOT NULL DEFAULT (now()),
    PRIMARY KEY (id),
    FOREIGN KEY(analysis_id) REFERENCES analyses (id) ON DELETE CASCADE,
    CONSTRAINT uq_position UNIQUE (analysis_id, position)
);

CREATE INDEX ix_recommendations_analysis_id ON recommendations (analysis_id);

CREATE TABLE skill_matches (
    analysis_id INTEGER NOT NULL,
    kind VARCHAR(64) NOT NULL,
    name VARCHAR(255) NOT NULL,
    id INTEGER NOT NULL AUTO_INCREMENT,
    created_at DATETIME NOT NULL DEFAULT (now()),
    PRIMARY KEY (id),
    FOREIGN KEY(analysis_id) REFERENCES analyses (id) ON DELETE CASCADE,
    CONSTRAINT uq_match UNIQUE (analysis_id, kind, name)
);

CREATE INDEX ix_skill_matches_analysis_id ON skill_matches (analysis_id);

INSERT INTO alembic_version (version_num) VALUES ('70afe2f6ddd3');

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    fam TEXT NOT NULL,
    name TEXT NOT NULL,
    otc TEXT,
    phone TEXT NOT NULL
);

CREATE TABLE pereval (
    id SERIAL PRIMARY KEY,

    beauty_title TEXT,
    title TEXT NOT NULL,
    other_titles TEXT,
    connect TEXT,

    add_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    user_id INTEGER NOT NULL REFERENCES users(id),

    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    height INTEGER NOT NULL,

    status TEXT CHECK (status IN ('new','pending','accepted','rejected')) DEFAULT 'new'
);

CREATE TABLE level (
    id SERIAL PRIMARY KEY,
    pereval_id INTEGER UNIQUE REFERENCES pereval(id) ON DELETE CASCADE,

    winter TEXT,
    summer TEXT,
    autumn TEXT,
    spring TEXT
);

CREATE TABLE images (
    id SERIAL PRIMARY KEY,
    pereval_id INTEGER REFERENCES pereval(id) ON DELETE CASCADE,

    data TEXT,
    title TEXT
);

CREATE INDEX idx_pereval_user ON pereval(user_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_pereval_status ON pereval(status);
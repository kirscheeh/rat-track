# Rat-Track

To keep the overview of the costs, appointments, medications and general health of my mischief, this application arised.

## Set Up
- get docker and docker compose on your machine
- check the compose.yaml and potentially adapt the ports, defintely add username and password
- clone this reposiory obviously
- ``docker compose up -d` and everything is running!
- if you have not changed a thing, you can see the website at http://localhost:9104

# TODO
- fix some of the API calls, not working reliably yet (made a mistake in update/create with the ids )


# Database Setup

CREATE TABLE rats (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    birthday DATE NOT NULL,
    sex VARCHAR(1) NOT NULL CHECK (sex IN ('m', 'f')),
    deathday DATE,
    color VARCHAR(100),
    eye_color VARCHAR(20),
    characteristics TEXT,
    notes TEXT
);


CREATE INDEX idx_rats_birthday ON rats (birthday);
CREATE INDEX idx_rats_sex ON rats (sex);

CREATE UNIQUE INDEX unique_living_rat_name 
ON rats (name) 
WHERE deathday IS NULL;

CREATE TABLE weights (
    id SERIAL PRIMARY KEY,
    rat_id INTEGER NOT NULL REFERENCES rats(id) ON DELETE CASCADE,
    weight_g INTEGER NOT NULL CHECK (weight_g > 0),
    weighed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    notes TEXT
);

-- Composite index for efficient queries
CREATE INDEX idx_rat_weighed_at ON weights (rat_id, weighed_at);

-- Create enum type first
CREATE TYPE status_enum AS ENUM ('scheduled', 'completed', 'cancelled', 'no_show');

CREATE TABLE vet_appts (
    id SERIAL PRIMARY KEY,
    rat_id INTEGER NOT NULL REFERENCES rats(id) ON DELETE CASCADE,
    appt_date TIMESTAMP NOT NULL,
    reason VARCHAR(255) NOT NULL,
    vet_name VARCHAR(100),
    vet_clinic VARCHAR(150),
    diagnosis TEXT,
    treatment_plan TEXT,
    cost DECIMAL(10, 2),
    notes TEXT,
    status status_enum NOT NULL DEFAULT 'scheduled',
    follow_up_needed BOOLEAN DEFAULT FALSE
);

-- Indexes for performance
CREATE INDEX idx_rat_appt_date ON vet_appts (rat_id, appt_date);
CREATE INDEX idx_appt_date_status ON vet_appts (appt_date, status);

CREATE TABLE treatments (
    id SERIAL PRIMARY KEY,
    rat_id INTEGER NOT NULL REFERENCES rats(id) ON DELETE CASCADE,
    medication_name VARCHAR(100) NOT NULL,
    dosage VARCHAR(50) NOT NULL,
    frequency VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    notes TEXT,
    CONSTRAINT check_treatment_dates CHECK (end_date >= start_date)
);

-- Index for finding active treatments
CREATE INDEX idx_rat_treatment_dates ON treatments (rat_id, start_date, end_date);
CREATE INDEX idx_medication_name ON treatments (medication_name);
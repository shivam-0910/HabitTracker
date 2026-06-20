-- Habits Table
CREATE TABLE IF NOT EXISTS habits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    type TEXT NOT NULL,              -- 'checkbox' or 'time_based'
    target_time INTEGER DEFAULT 0,   -- Target minutes (for time-based habits)
    color TEXT DEFAULT '#FF4081',    -- Habit card color
    icon TEXT DEFAULT 'fire',        -- Icon identifier
    streak_rule TEXT DEFAULT 'strict', -- 'strict', 'flexible', 'custom'
    grace_period INTEGER DEFAULT 1,  -- Days allowed to miss (for custom rule)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT 1,
    sort_order INTEGER DEFAULT 0     -- User-defined display order
);

-- Completions Table (Daily Records)
CREATE TABLE IF NOT EXISTS completions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    habit_id INTEGER NOT NULL,
    date DATE NOT NULL,
    completed BOOLEAN DEFAULT 0,
    time_spent INTEGER DEFAULT 0,    -- SECONDS (not minutes!)
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (habit_id) REFERENCES habits (id) ON DELETE CASCADE,
    UNIQUE(habit_id, date)           -- One record per habit per day
);

-- Analytics Cache (Performance Optimization)
CREATE TABLE IF NOT EXISTS analytics_cache (
    habit_id INTEGER PRIMARY KEY,
    current_streak INTEGER DEFAULT 0,
    longest_streak INTEGER DEFAULT 0,
    total_completions INTEGER DEFAULT 0,
    completion_rate REAL DEFAULT 0.0,
    avg_time_spent REAL DEFAULT 0.0, -- Average minutes for time-based habits
    last_completed_date DATE,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (habit_id) REFERENCES habits (id) ON DELETE CASCADE
);

-- App Settings Table
CREATE TABLE IF NOT EXISTS app_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for Performance
CREATE INDEX IF NOT EXISTS idx_completions_date ON completions(date);
CREATE INDEX IF NOT EXISTS idx_completions_habit ON completions(habit_id);
CREATE INDEX IF NOT EXISTS idx_completions_habit_date ON completions(habit_id, date);
CREATE INDEX IF NOT EXISTS idx_habits_active ON habits(is_active);
CREATE INDEX IF NOT EXISTS idx_habits_sort ON habits(sort_order);

-- Triggers for Auto-updating timestamps
CREATE TRIGGER IF NOT EXISTS update_completion_timestamp 
AFTER UPDATE ON completions
BEGIN
    UPDATE completions SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER IF NOT EXISTS update_settings_timestamp 
AFTER UPDATE ON app_settings
BEGIN
    UPDATE app_settings SET updated_at = CURRENT_TIMESTAMP WHERE key = NEW.key;
END;

-- Insert default app settings
INSERT OR IGNORE INTO app_settings (key, value) VALUES 
    ('last_backup_date', ''),
    ('backup_reminder_enabled', 'true'),
    ('theme', 'vibrant'),
    ('first_launch', 'true');
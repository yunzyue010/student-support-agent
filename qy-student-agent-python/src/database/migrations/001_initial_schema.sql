-- MySQL 数据库初始化脚本
-- 执行: mysql -u root -p qy_student_agent < 001_initial_schema.sql

-- 设置字符集
SET NAMES utf8mb4;
SET character_set_client = utf8mb4;
SET character_set_connection = utf8mb4;
SET character_set_results = utf8mb4;
ALTER DATABASE qy_student_agent CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

-- 学生知识图谱表
CREATE TABLE IF NOT EXISTS students (
  student_id VARCHAR(100) PRIMARY KEY,
  name VARCHAR(200) NOT NULL,
  level ENUM('elementary', 'middle', 'high', 'college', 'professional') NOT NULL,
  learning_style ENUM('visual', 'auditory', 'kinesthetic', 'reading') DEFAULT 'visual',
  attention_span INT DEFAULT 25,
  preferred_difficulty INT DEFAULT 3,
  total_sessions INT DEFAULT 0,
  total_learning_minutes INT DEFAULT 0,
  average_score FLOAT DEFAULT 0,
  streak_days INT DEFAULT 0,
  last_active_date DATETIME,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 概念掌握度表
CREATE TABLE IF NOT EXISTS concepts (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id VARCHAR(100) NOT NULL,
  concept_name VARCHAR(200) NOT NULL,
  subject VARCHAR(50) DEFAULT 'general',
  mastery_level INT DEFAULT 0,
  last_reviewed DATETIME,
  next_review DATETIME,
  common_mistakes JSON,
  related_concepts JSON,
  times_practiced INT DEFAULT 0,
  times_correct INT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
  UNIQUE KEY uk_student_concept (student_id, concept_name),
  INDEX idx_student (student_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 学习历史表
CREATE TABLE IF NOT EXISTS learning_history (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id VARCHAR(100) NOT NULL,
  topic VARCHAR(200) NOT NULL,
  subject VARCHAR(50) DEFAULT 'general',
  duration INT NOT NULL,
  phase VARCHAR(50),
  success BOOLEAN DEFAULT FALSE,
  score FLOAT,
  concepts_mastered JSON,
  concepts_need_review JSON,
  problems_attempted INT DEFAULT 0,
  problems_correct INT DEFAULT 0,
  notes TEXT,
  emotion_state JSON,
  session_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
  INDEX idx_student_date (student_id, session_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 教学会话表
CREATE TABLE IF NOT EXISTS teaching_sessions (
  session_id VARCHAR(100) PRIMARY KEY,
  student_id VARCHAR(100) NOT NULL,
  topic VARCHAR(200) NOT NULL,
  current_phase VARCHAR(50),
  progress JSON,
  affective_state JSON,
  messages JSON,
  started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  last_activity_at DATETIME,
  completed_at DATETIME,
  FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 学习流程表
CREATE TABLE IF NOT EXISTS learning_flows (
  flow_id VARCHAR(100) PRIMARY KEY,
  student_id VARCHAR(100) NOT NULL,
  topic VARCHAR(200) NOT NULL,
  subject VARCHAR(50) DEFAULT 'general',
  current_phase ENUM('learn', 'practice', 'test', 'completed', 'abandoned') DEFAULT 'learn',
  learn_progress INT DEFAULT 0,
  learn_completed BOOLEAN DEFAULT FALSE,
  learn_data JSON,
  learn_last_accessed DATETIME,
  practice_progress INT DEFAULT 0,
  practice_completed BOOLEAN DEFAULT FALSE,
  practice_data JSON,
  practice_last_accessed DATETIME,
  test_progress INT DEFAULT 0,
  test_completed BOOLEAN DEFAULT FALSE,
  test_data JSON,
  test_last_accessed DATETIME,
  started_at DATETIME,
  last_accessed_at DATETIME,
  completed_at DATETIME,
  FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
  INDEX idx_student_phase (student_id, current_phase)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- AI 内容缓存表
CREATE TABLE IF NOT EXISTS content_cache (
  id INT AUTO_INCREMENT PRIMARY KEY,
  cache_key VARCHAR(500) NOT NULL,
  content_type VARCHAR(50) NOT NULL COMMENT 'explain, practice, flashcard, mindmap, recommend',
  topic VARCHAR(200) NOT NULL,
  params TEXT DEFAULT '{}',
  content TEXT NOT NULL,
  hit_count INT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uk_cache_key (cache_key),
  INDEX idx_cache_key (cache_key),
  INDEX idx_cache_type (content_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

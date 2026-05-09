from database.connection import databaseConfig
from logs import logging


def tablesCreation():
    try:
        db_config = databaseConfig()
        cursor = db_config.cursor()




    # --  users table 
        users_table = """CREATE TABLE IF NOT EXISTS users (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(150) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,

            role ENUM('admin', 'student') NOT NULL DEFAULT 'student',

            is_active BOOLEAN DEFAULT TRUE,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

            INDEX idx_email (email),
            INDEX idx_role (role)
        );"""


    # -- exam table 
        exams_table = """CREATE TABLE exams (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            description TEXT,

            duration INT NOT NULL,
            total_marks INT DEFAULT 0,

            created_by BIGINT NOT NULL, -- admin user id

            is_published BOOLEAN DEFAULT FALSE,
            start_time DATETIME,
            end_time DATETIME,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            CONSTRAINT fk_exam_admin
                FOREIGN KEY (created_by)
                REFERENCES users(id)
                ON DELETE RESTRICT
                ON UPDATE CASCADE,

            INDEX idx_admin (created_by),
            INDEX idx_visibility (is_published, start_time, end_time)
        );"""


    # -- Questions table 

        questions_table = """CREATE TABLE IF NOT EXISTS questions (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,
            exam_id BIGINT NOT NULL,

            question_text TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,

            correct_answer CHAR(1) NOT NULL,
            marks INT DEFAULT 1,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            CONSTRAINT fk_question_exam
                FOREIGN KEY (exam_id)
                REFERENCES exams(id)
                ON DELETE CASCADE
                ON UPDATE CASCADE,

            INDEX idx_exam (exam_id)
        );"""


    # -- responses table
        responses_table = """CREATE TABLE responses (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,

            user_id BIGINT NOT NULL,
            exam_id BIGINT NOT NULL,
            question_id BIGINT NOT NULL,

            selected_answer CHAR(1),
            is_correct BOOLEAN,

            answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            CONSTRAINT fk_resp_user
                FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            CONSTRAINT fk_resp_exam
                FOREIGN KEY (exam_id)
                REFERENCES exams(id)
                ON DELETE CASCADE,

            CONSTRAINT fk_resp_question
                FOREIGN KEY (question_id)
                REFERENCES questions(id)
                ON DELETE CASCADE,

            UNIQUE KEY unique_response (user_id, question_id),

            INDEX idx_user_exam (user_id, exam_id),
            INDEX idx_exam_question (exam_id, question_id)
        );"""


    # -- results Table
        results_table = """CREATE TABLE results (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,

            user_id BIGINT NOT NULL,
            exam_id BIGINT NOT NULL,

            score INT NOT NULL,
            total INT NOT NULL,
            percentage DECIMAL(5,2),

            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            CONSTRAINT fk_result_user
                FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            CONSTRAINT fk_result_exam
                FOREIGN KEY (exam_id)
                REFERENCES exams(id)
                ON DELETE CASCADE,

            UNIQUE KEY unique_result (user_id, exam_id),

            INDEX idx_user (user_id),
            INDEX idx_exam (exam_id)
        );"""

    # -- exam attempts
        exam_attempts_table = """CREATE TABLE exam_attempts (
            id BIGINT AUTO_INCREMENT PRIMARY KEY,

            user_id BIGINT NOT NULL,
            exam_id BIGINT NOT NULL,

            start_time DATETIME,
            end_time DATETIME,

            status ENUM('in_progress', 'submitted', 'timeout'),

            CONSTRAINT fk_attempt_user
                FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            CONSTRAINT fk_attempt_exam
                FOREIGN KEY (exam_id)
                REFERENCES exams(id)
                ON DELETE CASCADE,

            INDEX idx_attempt (user_id, exam_id),
            INDEX idx_status (status)
        );"""
        # execute all tables 
        cursor.execute(users_table)
        cursor.execute(exams_table)
        cursor.execute(questions_table)
        cursor.execute(responses_table)
        cursor.execute(results_table)
        cursor.execute(exam_attempts_table)
        
        logging.ingo("All tables created")
        return "All tables created"


    except Exception as e:
        logging.error(f"Somthing is wrrong in database/schema.py: {e}")
        return f"Somthing is wrrong in database/schema.py: {e}"


ge```sql
-- 1. 建立資料庫 (如果不存在)
CREATE DATABASE IF NOT EXISTS freelancer_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

-- 2. 切換到剛建立的資料庫
USE freelancer_db;

-- 3. 核心使用者表 (Users)
CREATE TABLE users (
    user_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    `role` ENUM('自由工作者', '雇主', '系統管理員') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRU[[MySQL table]]E NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. 工作者資料表 (Freelancer Profiles) - 1-to-1 to users
CREATE TABLE freelancer_profiles (
    profile_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    user_id CHAR(36) UNIQUE NOT NULL,
    full_name VARCHAR(100),
    bio TEXT,
    phone VARCHAR(50),
    avatar_url VARCHAR(500),
    visibility ENUM('公開', '僅受邀', '私人') DEFAULT '公開',
    social_links JSON, 
    reputation_score DECIMAL(3, 2) DEFAULT 5.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. 雇主資料表 (Employer Profiles) - 1-to-1 to users
CREATE TABLE employer_profiles (
    profile_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    user_id CHAR(36) UNIQUE NOT NULL,
    company_name VARCHAR(255),
    company_bio TEXT,
    company_logo_url VARCHAR(500),
    contact_email VARCHAR(255),
    contact_phone VARCHAR(50),
    social_links JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. 技能標籤主表 (Skill Tags) - 由系統管理
CREATE TABLE skill_tags (
    tag_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    name VARCHAR(100) UNIQUE NOT NULL,
    category VARCHAR(100),
    description TEXT,
    is_managed BOOLEAN DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. 工作者技能關聯表 (User Skill Tags) - M-to-N
CREATE TABLE user_skill_tags (
    user_skill_tag_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    profile_id CHAR(36) NOT NULL,
    tag_id CHAR(36) NOT NULL,
    familiarity_level INT DEFAULT 3,
    UNIQUE KEY uk_profile_tag (profile_id, tag_id),
    FOREIGN KEY (profile_id) REFERENCES freelancer_profiles(profile_id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES skill_tags(tag_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. 需求/案件表 (Projects)
CREATE TABLE projects (
    project_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    employer_id CHAR(36) NOT NULL, 
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    status ENUM('招募中', '已關閉', '已成案') DEFAULT '招募中',
    work_type ENUM('遠端', '實體', '混合') DEFAULT '遠端',
    location VARCHAR(255),
    budget_min DECIMAL(10, 2),
    budget_max DECIMAL(10, 2),
    proposals_deadline TIMESTAMP NULL,
    completion_deadline TIMESTAMP NULL,
    required_people INT DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (employer_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. 案件技能關聯表 (Project Skill Tags) - M-to-N
CREATE TABLE project_skill_tags (
    project_skill_tag_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    project_id CHAR(36) NOT NULL,
    tag_id CHAR(36) NOT NULL,
    UNIQUE KEY uk_project_tag (project_id, tag_id),
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES skill_tags(tag_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. 提案表 (Proposals)
CREATE TABLE proposals (
    proposal_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    project_id CHAR(36) NOT NULL,
    freelancer_id CHAR(36) NOT NULL,
    brief_description TEXT,
    attachment_url VARCHAR(500), 
    status VARCHAR(50) DEFAULT '已提交',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_project_freelancer (project_id, freelancer_id),
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE,
    FOREIGN KEY (freelancer_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 11. 合約表 (Contracts)
CREATE TABLE contracts (
    contract_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    project_id CHAR(36) NOT NULL,
    proposal_id CHAR(36) UNIQUE NOT NULL,
    employer_id CHAR(36) NOT NULL,
    freelancer_id CHAR(36) NOT NULL,
    title VARCHAR(255) NOT NULL,
    
    -- (保持不變) 根據最新決策，我們放棄了結構化欄位，保留 content
    content TEXT NOT NULL,
    
    amount DECIMAL(10, 2) NOT NULL,
    start_date TIMESTAMP NOT NULL,
    end_date TIMESTAMP NOT NULL,
    
    -- (M7 狀態機重構)
    -- 移除了 '已簽訂', '驗收中'
    -- 新增了 '請求修改', '請求終止', '要求驗收' 相關狀態
    status ENUM(
        '協商中', '進行中', 
        '雇主請求修改', '工作者請求修改', 
        '雇主請求終止', '工作者請求終止', 
        '工作者要求驗收', '已完成', '終止'
    ) DEFAULT '協商中',
    
    version INT DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE RESTRICT,
    FOREIGN KEY (proposal_id) REFERENCES proposals(proposal_id) ON DELETE RESTRICT,
    FOREIGN KEY (employer_id) REFERENCES users(user_id) ON DELETE RESTRICT,
    FOREIGN KEY (freelancer_id) REFERENCES users(user_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 12. 交付物紀錄表 (Deliverables)
CREATE TABLE deliverables (
    deliverable_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    contract_id CHAR(36) NOT NULL,
    uploader_id CHAR(36) NOT NULL,
    description TEXT,
    file_url VARCHAR(500),
    acceptance_status VARCHAR(50) DEFAULT '待驗收', 
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (contract_id) REFERENCES contracts(contract_id) ON DELETE CASCADE,
    FOREIGN KEY (uploader_id) REFERENCES users(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 13. 評價表 (Reviews)
CREATE TABLE reviews (
    review_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    contract_id CHAR(36) NOT NULL,
    reviewer_id CHAR(36) NOT NULL,
    reviewee_id CHAR(36) NOT NULL,
    
    -- 雇主評工作者
    rating_communication_fw DECIMAL(2, 1),
    rating_professionalism_fw DECIMAL(2, 1),
    rating_punctuality_fw DECIMAL(2, 1),
    rating_quality_fw DECIMAL(2, 1),

    -- 工作者評雇主
    rating_communication_we DECIMAL(2, 1),
    rating_quality_we DECIMAL(2, 1),
    rating_compensation_we DECIMAL(2, 1),
    rating_process_we DECIMAL(2, 1),
    
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_review (contract_id, reviewer_id, reviewee_id),
    FOREIGN KEY (contract_id) REFERENCES contracts(contract_id) ON DELETE RESTRICT,
    FOREIGN KEY (reviewer_id) REFERENCES users(user_id),
    FOREIGN KEY (reviewee_id) REFERENCES users(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 14. 聊天室主表 (Chat Rooms)
CREATE TABLE chat_rooms (
    room_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    context_project_id CHAR(36),
    context_contract_id CHAR(36),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (context_project_id) REFERENCES projects(project_id) ON DELETE SET NULL,
    FOREIGN KEY (context_contract_id) REFERENCES contracts(contract_id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 15. 聊天室參與者 (Chat Room Participants) - M-to-N
CREATE TABLE chat_room_participants (
    participant_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    room_id CHAR(36) NOT NULL,
    user_id CHAR(36) NOT NULL,
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_room_user (room_id, user_id),
    FOREIGN KEY (room_id) REFERENCES chat_rooms(room_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 16. 訊息表 (Messages)
CREATE TABLE messages (
    message_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    room_id CHAR(36) NOT NULL,
    sender_id CHAR(36) NOT NULL,
    content_type VARCHAR(50) DEFAULT 'text', -- 'text' or 'file'
    content TEXT,
    attachment_url VARCHAR(500),
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (room_id) REFERENCES chat_rooms(room_id) ON DELETE CASCADE,
    FOREIGN KEY (sender_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 17. 通知表 (Notifications)
CREATE TABLE notifications (
    notification_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    user_id CHAR(36) NOT NULL,
    title VARCHAR(255),
    message TEXT,
    link_url VARCHAR(500),
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 18. 檢舉表 (Reports)
CREATE TABLE reports (
    report_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    reporter_id CHAR(36) NOT NULL,
    reported_user_id CHAR(36),
    reported_project_id CHAR(36),
    reported_proposal_id CHAR(36),
    reason TEXT NOT NULL,
    status ENUM('待處理', '已處理', '忽略') DEFAULT '待處理',
    admin_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (reporter_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (reported_user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    FOREIGN KEY (reported_project_id) REFERENCES projects(project_id) ON DELETE SET NULL,
    FOREIGN KEY (reported_proposal_id) REFERENCES proposals(proposal_id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 19. 審計日誌 (Audit Logs) - 僅管理員
CREATE TABLE audit_logs (
    log_id CHAR(36) PRIMARY KEY DEFAULT (UUID()),
    admin_id CHAR(36) NOT NULL,
    `action` VARCHAR(255) NOT NULL,
    target_resource_type VARCHAR(100),
    target_resource_id CHAR(36),
    details JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (admin_id) REFERENCES users(user_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```
-- Create database
CREATE DATABASE ClarityGuardDB;
GO

-- Use the database
USE ClarityGuardDB;
GO

-- Table: jobs
CREATE TABLE jobs (
    id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    filename NVARCHAR(255) NOT NULL,
    file_type NVARCHAR(10) NOT NULL CHECK (file_type IN ('audio', 'video')),
    file_path NVARCHAR(500) NOT NULL,
    status NVARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    duration_seconds FLOAT,
    error_message NVARCHAR(MAX),
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    analyzed_at DATETIME2
);
GO

-- Table: detections
CREATE TABLE detections (
    id INT PRIMARY KEY IDENTITY(1,1),
    job_id UNIQUEIDENTIFIER NOT NULL FOREIGN KEY REFERENCES jobs(id) ON DELETE CASCADE,
    category NVARCHAR(50) NOT NULL CHECK (category IN ('hate_speech', 'nudity', 'violence', 'threat')),
    confidence FLOAT NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    timestamp_start FLOAT NOT NULL,
    timestamp_end FLOAT NOT NULL,
    transcript_snippet NVARCHAR(MAX),
    frame_number INT,
    bounding_box NVARCHAR(MAX),
    severity NVARCHAR(10) NOT NULL CHECK (severity IN ('low', 'medium', 'high')),
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE()
);
GO

-- Table: settings
CREATE TABLE settings (
    id INT PRIMARY KEY DEFAULT 1,
    language NVARCHAR(10) NOT NULL DEFAULT 'en',
    threshold_hate_speech FLOAT NOT NULL DEFAULT 0.7 CHECK (threshold_hate_speech >= 0 AND threshold_hate_speech <= 1),
    threshold_nudity FLOAT NOT NULL DEFAULT 0.6 CHECK (threshold_nudity >= 0 AND threshold_nudity <= 1),
    threshold_violence FLOAT NOT NULL DEFAULT 0.65 CHECK (threshold_violence >= 0 AND threshold_violence <= 1),
    threshold_threat FLOAT NOT NULL DEFAULT 0.7 CHECK (threshold_threat >= 0 AND threshold_threat <= 1),
    updated_at DATETIME2 NOT NULL DEFAULT GETUTCDATE()
);
GO

-- Insert default settings
INSERT INTO settings (id, language, threshold_hate_speech, threshold_nudity, threshold_violence, threshold_threat)
VALUES (1, 'en', 0.7, 0.6, 0.65, 0.7);
GO

-- Create indexes for better query performance
CREATE INDEX idx_jobs_status ON jobs(status);
CREATE INDEX idx_jobs_created_at ON jobs(created_at);
CREATE INDEX idx_detections_job_id ON detections(job_id);
CREATE INDEX idx_detections_category ON detections(category);
GO
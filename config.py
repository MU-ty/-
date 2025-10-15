"""
配置文件
包含应用的各项配置参数
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """应用配置类"""
    
    # Flask配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = True
    
    # 九格大模型API配置
    JIUGE_API_KEY = os.environ.get('JIUGE_API_KEY') or 'your-api-key-here'
    JIUGE_API_URL = 'https://api.jiuge.com/v1/chat/completions'  # 示例URL，需根据实际情况修改
    
    # GitHub API配置
    GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN') or ''
    
    # 应用配置
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB
    ALLOWED_EXTENSIONS = {'zip', 'tar', 'gz'}
    
    # 分析配置
    ANALYSIS_WEIGHTS = {
        'code_quality': 0.30,      # 代码质量权重 30%
        'documentation': 0.25,      # 文档完整性权重 25%
        'activity': 0.20,           # 项目活跃度权重 20%
        'community': 0.15,          # 社区健康度权重 15%
        'maintenance': 0.10         # 维护状态权重 10%
    }
    
    # 质量等级定义
    QUALITY_LEVELS = {
        'excellent': {'min': 90, 'label': '优秀', 'color': '#28a745'},
        'good': {'min': 75, 'label': '良好', 'color': '#17a2b8'},
        'fair': {'min': 60, 'label': '中等', 'color': '#ffc107'},
        'poor': {'min': 0, 'label': '较差', 'color': '#dc3545'}
    }
    
    # 代码分析阈值
    CODE_QUALITY_THRESHOLDS = {
        'maintainability_index': {'excellent': 80, 'good': 65, 'fair': 50},
        'complexity': {'low': 10, 'medium': 20, 'high': 30},
        'test_coverage': {'excellent': 80, 'good': 60, 'fair': 40}
    }

# 创建配置实例
config = Config()

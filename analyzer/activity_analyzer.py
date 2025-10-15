"""
活跃度分析器
分析项目的开发活跃度和维护状态
"""
import os
import subprocess
from datetime import datetime, timedelta

class ActivityAnalyzer:
    """活跃度分析器"""
    
    def __init__(self, project_path):
        self.project_path = project_path
        self.results = {
            'activity_score': 0,
            'is_git_repo': False,
            'last_commit_date': None,
            'total_commits': 0,
            'contributors': 0,
            'commits_last_month': 0,
            'commits_last_3months': 0,
            'commits_last_year': 0,
            'activity_level': 'unknown',
            'maintenance_status': 'unknown'
        }
    
    def analyze(self):
        """执行活跃度分析"""
        print("📈 开始活跃度分析...")
        
        # 检查是否为Git仓库
        self._check_git_repo()
        
        if self.results['is_git_repo']:
            # 分析Git历史
            self._analyze_git_history()
        else:
            # 基于文件修改时间分析
            self._analyze_file_timestamps()
        
        # 计算活跃度评分
        self._calculate_score()
        
        print(f"✅ 活跃度分析完成，评分: {self.results['activity_score']:.1f}/100")
        
        return self.results
    
    def _check_git_repo(self):
        """检查是否为Git仓库"""
        git_dir = os.path.join(self.project_path, '.git')
        self.results['is_git_repo'] = os.path.exists(git_dir) and os.path.isdir(git_dir)
    
    def _analyze_git_history(self):
        """分析Git提交历史"""
        try:
            # 切换到项目目录
            original_dir = os.getcwd()
            os.chdir(self.project_path)
            
            # 获取总提交数
            result = subprocess.run(
                ['git', 'rev-list', '--count', 'HEAD'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                self.results['total_commits'] = int(result.stdout.strip())
            
            # 获取最后提交日期
            result = subprocess.run(
                ['git', 'log', '-1', '--format=%ci'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                date_str = result.stdout.strip()
                if date_str:
                    self.results['last_commit_date'] = date_str.split()[0]
            
            # 获取贡献者数量
            result = subprocess.run(
                ['git', 'shortlog', '-sn', 'HEAD'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                contributors = result.stdout.strip().split('\n')
                self.results['contributors'] = len([c for c in contributors if c.strip()])
            
            # 获取最近的提交数
            now = datetime.now()
            
            # 最近一个月
            one_month_ago = (now - timedelta(days=30)).strftime('%Y-%m-%d')
            result = subprocess.run(
                ['git', 'rev-list', '--count', f'--since={one_month_ago}', 'HEAD'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                self.results['commits_last_month'] = int(result.stdout.strip())
            
            # 最近三个月
            three_months_ago = (now - timedelta(days=90)).strftime('%Y-%m-%d')
            result = subprocess.run(
                ['git', 'rev-list', '--count', f'--since={three_months_ago}', 'HEAD'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                self.results['commits_last_3months'] = int(result.stdout.strip())
            
            # 最近一年
            one_year_ago = (now - timedelta(days=365)).strftime('%Y-%m-%d')
            result = subprocess.run(
                ['git', 'rev-list', '--count', f'--since={one_year_ago}', 'HEAD'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                self.results['commits_last_year'] = int(result.stdout.strip())
            
            # 恢复原目录
            os.chdir(original_dir)
            
        except Exception as e:
            print(f"分析Git历史时出错: {e}")
            # 如果Git命令失败，回退到文件时间戳分析
            self._analyze_file_timestamps()
    
    def _analyze_file_timestamps(self):
        """基于文件修改时间分析活跃度"""
        latest_timestamp = 0
        file_count = 0
        
        for root, dirs, files in os.walk(self.project_path):
            dirs[:] = [d for d in dirs if not d.startswith('.') and 
                      d not in ['node_modules', 'venv', '__pycache__', 'build', 'dist']]
            
            for file in files:
                if not file.startswith('.'):
                    filepath = os.path.join(root, file)
                    try:
                        mtime = os.path.getmtime(filepath)
                        if mtime > latest_timestamp:
                            latest_timestamp = mtime
                        file_count += 1
                    except:
                        pass
        
        if latest_timestamp > 0:
            last_modified = datetime.fromtimestamp(latest_timestamp)
            self.results['last_commit_date'] = last_modified.strftime('%Y-%m-%d')
            
            # 估算活跃度
            days_since_update = (datetime.now() - last_modified).days
            
            if days_since_update < 30:
                self.results['commits_last_month'] = 1
            if days_since_update < 90:
                self.results['commits_last_3months'] = 1
            if days_since_update < 365:
                self.results['commits_last_year'] = 1
    
    def _calculate_score(self):
        """计算活跃度评分"""
        score = 0
        
        # 基于最后提交时间评分 (40分)
        if self.results['last_commit_date']:
            try:
                last_commit = datetime.strptime(self.results['last_commit_date'], '%Y-%m-%d')
                days_since_commit = (datetime.now() - last_commit).days
                
                if days_since_commit <= 7:
                    score += 40
                    self.results['activity_level'] = 'very_active'
                    self.results['maintenance_status'] = 'actively_maintained'
                elif days_since_commit <= 30:
                    score += 35
                    self.results['activity_level'] = 'active'
                    self.results['maintenance_status'] = 'actively_maintained'
                elif days_since_commit <= 90:
                    score += 25
                    self.results['activity_level'] = 'moderate'
                    self.results['maintenance_status'] = 'maintained'
                elif days_since_commit <= 365:
                    score += 15
                    self.results['activity_level'] = 'low'
                    self.results['maintenance_status'] = 'slowly_maintained'
                else:
                    score += 5
                    self.results['activity_level'] = 'inactive'
                    self.results['maintenance_status'] = 'potentially_abandoned'
            except:
                pass
        
        # 基于提交数量评分 (30分)
        if self.results['commits_last_month'] > 10:
            score += 30
        elif self.results['commits_last_month'] > 5:
            score += 25
        elif self.results['commits_last_3months'] > 10:
            score += 20
        elif self.results['commits_last_3months'] > 3:
            score += 15
        elif self.results['commits_last_year'] > 5:
            score += 10
        elif self.results['total_commits'] > 10:
            score += 5
        
        # 基于贡献者数量评分 (20分)
        if self.results['contributors'] >= 10:
            score += 20
        elif self.results['contributors'] >= 5:
            score += 15
        elif self.results['contributors'] >= 3:
            score += 10
        elif self.results['contributors'] >= 1:
            score += 5
        
        # 总提交数评分 (10分)
        if self.results['total_commits'] >= 100:
            score += 10
        elif self.results['total_commits'] >= 50:
            score += 7
        elif self.results['total_commits'] >= 20:
            score += 5
        elif self.results['total_commits'] >= 5:
            score += 3
        
        self.results['activity_score'] = min(score, 100)

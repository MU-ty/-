"""
代码质量分析器
分析项目的代码质量指标
"""
import os
import json
from pathlib import Path
import subprocess

class CodeAnalyzer:
    """代码质量分析器"""
    
    def __init__(self, project_path):
        self.project_path = project_path
        self.results = {
            'total_files': 0,
            'total_lines': 0,
            'python_files': 0,
            'javascript_files': 0,
            'java_files': 0,
            'other_files': 0,
            'code_quality_score': 0,
            'maintainability_index': 0,
            'complexity_score': 0,
            'code_smells': [],
            'file_analysis': []
        }
    
    def analyze(self):
        """执行代码质量分析"""
        print("📝 开始代码质量分析...")
        
        # 统计文件信息
        self._count_files()
        
        # 分析代码质量
        self._analyze_code_quality()
        
        # 计算综合评分
        self._calculate_score()
        
        print(f"✅ 代码质量分析完成，评分: {self.results['code_quality_score']:.1f}/100")
        
        return self.results
    
    def _count_files(self):
        """统计文件数量和代码行数"""
        extensions = {
            '.py': 'python_files',
            '.js': 'javascript_files',
            '.jsx': 'javascript_files',
            '.ts': 'javascript_files',
            '.tsx': 'javascript_files',
            '.java': 'java_files',
            '.c': 'other_files',
            '.cpp': 'other_files',
            '.h': 'other_files',
            '.go': 'other_files',
            '.rs': 'other_files',
        }
        
        for root, dirs, files in os.walk(self.project_path):
            # 跳过隐藏文件夹和常见的依赖文件夹
            dirs[:] = [d for d in dirs if not d.startswith('.') and 
                      d not in ['node_modules', 'venv', '__pycache__', 'build', 'dist']]
            
            for file in files:
                if file.startswith('.'):
                    continue
                
                filepath = os.path.join(root, file)
                ext = os.path.splitext(file)[1].lower()
                
                self.results['total_files'] += 1
                
                # 统计代码行数
                try:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                        lines = len(f.readlines())
                        self.results['total_lines'] += lines
                except:
                    pass
                
                # 按语言分类
                if ext in extensions:
                    file_type = extensions[ext]
                    self.results[file_type] += 1
                else:
                    self.results['other_files'] += 1
    
    def _analyze_code_quality(self):
        """分析代码质量"""
        # 分析Python文件
        if self.results['python_files'] > 0:
            self._analyze_python_files()
        
        # 检查代码规范
        self._check_code_standards()
        
        # 检查代码复杂度
        self._analyze_complexity()
    
    def _analyze_python_files(self):
        """分析Python文件质量"""
        python_files = []
        
        for root, dirs, files in os.walk(self.project_path):
            dirs[:] = [d for d in dirs if not d.startswith('.') and 
                      d not in ['node_modules', 'venv', '__pycache__', 'build', 'dist']]
            
            for file in files:
                if file.endswith('.py') and not file.startswith('.'):
                    python_files.append(os.path.join(root, file))
        
        # 对每个Python文件进行分析
        for py_file in python_files[:10]:  # 限制分析前10个文件
            try:
                file_analysis = self._analyze_single_python_file(py_file)
                self.results['file_analysis'].append(file_analysis)
            except Exception as e:
                print(f"分析文件 {py_file} 时出错: {e}")
    
    def _analyze_single_python_file(self, filepath):
        """分析单个Python文件"""
        analysis = {
            'file': os.path.basename(filepath),
            'path': filepath,
            'lines': 0,
            'functions': 0,
            'classes': 0,
            'complexity': 'low',
            'issues': []
        }
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                lines = content.split('\n')
                analysis['lines'] = len(lines)
                
                # 简单统计函数和类的数量
                analysis['functions'] = content.count('def ')
                analysis['classes'] = content.count('class ')
                
                # 检查基本代码问题
                issues = []
                if 'TODO' in content:
                    issues.append('包含TODO标记')
                if 'FIXME' in content:
                    issues.append('包含FIXME标记')
                if analysis['lines'] > 500:
                    issues.append('文件过长(>500行)')
                
                analysis['issues'] = issues
                
                # 估算复杂度
                if analysis['functions'] > 20 or analysis['classes'] > 10:
                    analysis['complexity'] = 'high'
                elif analysis['functions'] > 10 or analysis['classes'] > 5:
                    analysis['complexity'] = 'medium'
                
        except Exception as e:
            analysis['issues'].append(f'分析错误: {str(e)}')
        
        return analysis
    
    def _check_code_standards(self):
        """检查代码规范"""
        # 检查是否有README
        readme_exists = any(
            os.path.exists(os.path.join(self.project_path, name))
            for name in ['README.md', 'README.rst', 'README.txt', 'readme.md']
        )
        
        if not readme_exists:
            self.results['code_smells'].append({
                'type': 'documentation',
                'severity': 'medium',
                'message': '缺少README文件'
            })
        
        # 检查是否有配置文件
        has_gitignore = os.path.exists(os.path.join(self.project_path, '.gitignore'))
        if not has_gitignore:
            self.results['code_smells'].append({
                'type': 'configuration',
                'severity': 'low',
                'message': '缺少.gitignore文件'
            })
        
        # 检查Python项目特定文件
        if self.results['python_files'] > 0:
            has_requirements = os.path.exists(os.path.join(self.project_path, 'requirements.txt'))
            has_setup = os.path.exists(os.path.join(self.project_path, 'setup.py'))
            
            if not (has_requirements or has_setup):
                self.results['code_smells'].append({
                    'type': 'dependency',
                    'severity': 'medium',
                    'message': '缺少依赖管理文件(requirements.txt或setup.py)'
                })
    
    def _analyze_complexity(self):
        """分析代码复杂度"""
        # 基于文件数量和代码行数估算复杂度
        avg_lines_per_file = self.results['total_lines'] / max(self.results['total_files'], 1)
        
        if avg_lines_per_file > 300:
            complexity_score = 50
            self.results['code_smells'].append({
                'type': 'complexity',
                'severity': 'medium',
                'message': f'平均文件行数较多({avg_lines_per_file:.0f}行/文件)'
            })
        elif avg_lines_per_file > 200:
            complexity_score = 70
        else:
            complexity_score = 90
        
        self.results['complexity_score'] = complexity_score
    
    def _calculate_score(self):
        """计算综合代码质量评分"""
        score = 100
        
        # 根据代码规模调整
        if self.results['total_files'] == 0:
            score = 0
        elif self.results['total_lines'] < 100:
            score -= 20  # 项目太小
        
        # 根据代码问题扣分
        for smell in self.results['code_smells']:
            if smell['severity'] == 'high':
                score -= 15
            elif smell['severity'] == 'medium':
                score -= 10
            else:
                score -= 5
        
        # 复杂度影响
        score = score * 0.7 + self.results['complexity_score'] * 0.3
        
        # 确保分数在合理范围内
        score = max(0, min(100, score))
        
        self.results['code_quality_score'] = score
        self.results['maintainability_index'] = score * 0.9  # 可维护性略低于总分

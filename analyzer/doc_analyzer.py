"""
文档分析器
分析项目的文档完整性和质量
"""
import os
import re

class DocumentationAnalyzer:
    """文档分析器"""
    
    def __init__(self, project_path):
        self.project_path = project_path
        self.results = {
            'documentation_score': 0,
            'has_readme': False,
            'has_license': False,
            'has_contributing': False,
            'has_changelog': False,
            'has_api_docs': False,
            'readme_quality': 0,
            'doc_completeness': 0,
            'doc_files': [],
            'missing_docs': []
        }
    
    def analyze(self):
        """执行文档分析"""
        print("📚 开始文档分析...")
        
        # 检查必要文档
        self._check_essential_docs()
        
        # 分析README质量
        self._analyze_readme()
        
        # 检查代码注释
        self._check_code_comments()
        
        # 计算文档评分
        self._calculate_score()
        
        print(f"✅ 文档分析完成，评分: {self.results['documentation_score']:.1f}/100")
        
        return self.results
    
    def _check_essential_docs(self):
        """检查必要的文档文件"""
        # README文件
        readme_files = ['README.md', 'README.rst', 'README.txt', 'readme.md', 'Readme.md']
        for readme in readme_files:
            readme_path = os.path.join(self.project_path, readme)
            if os.path.exists(readme_path):
                self.results['has_readme'] = True
                self.results['doc_files'].append({
                    'name': readme,
                    'type': 'README',
                    'size': os.path.getsize(readme_path)
                })
                break
        
        if not self.results['has_readme']:
            self.results['missing_docs'].append('README文件')
        
        # LICENSE文件
        license_files = ['LICENSE', 'LICENSE.md', 'LICENSE.txt', 'COPYING']
        for license_file in license_files:
            license_path = os.path.join(self.project_path, license_file)
            if os.path.exists(license_path):
                self.results['has_license'] = True
                self.results['doc_files'].append({
                    'name': license_file,
                    'type': 'LICENSE',
                    'size': os.path.getsize(license_path)
                })
                break
        
        if not self.results['has_license']:
            self.results['missing_docs'].append('LICENSE文件')
        
        # CONTRIBUTING文件
        contributing_files = ['CONTRIBUTING.md', 'CONTRIBUTING.rst', 'CONTRIBUTING.txt']
        for contrib in contributing_files:
            contrib_path = os.path.join(self.project_path, contrib)
            if os.path.exists(contrib_path):
                self.results['has_contributing'] = True
                self.results['doc_files'].append({
                    'name': contrib,
                    'type': 'CONTRIBUTING',
                    'size': os.path.getsize(contrib_path)
                })
                break
        
        # CHANGELOG文件
        changelog_files = ['CHANGELOG.md', 'CHANGELOG.rst', 'CHANGELOG.txt', 'HISTORY.md']
        for changelog in changelog_files:
            changelog_path = os.path.join(self.project_path, changelog)
            if os.path.exists(changelog_path):
                self.results['has_changelog'] = True
                self.results['doc_files'].append({
                    'name': changelog,
                    'type': 'CHANGELOG',
                    'size': os.path.getsize(changelog_path)
                })
                break
        
        # 检查API文档
        docs_dirs = ['docs', 'doc', 'documentation', 'api-docs']
        for docs_dir in docs_dirs:
            docs_path = os.path.join(self.project_path, docs_dir)
            if os.path.exists(docs_path) and os.path.isdir(docs_path):
                self.results['has_api_docs'] = True
                break
    
    def _analyze_readme(self):
        """分析README文件质量"""
        if not self.results['has_readme']:
            self.results['readme_quality'] = 0
            return
        
        # 查找README文件
        readme_path = None
        readme_files = ['README.md', 'README.rst', 'README.txt', 'readme.md', 'Readme.md']
        for readme in readme_files:
            path = os.path.join(self.project_path, readme)
            if os.path.exists(path):
                readme_path = path
                break
        
        if not readme_path:
            return
        
        try:
            with open(readme_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            quality_score = 0
            max_score = 100
            
            # 检查README长度
            if len(content) > 500:
                quality_score += 20
            elif len(content) > 200:
                quality_score += 10
            
            # 检查常见章节
            sections = {
                '项目简介|项目介绍|Introduction|About|Description': 15,
                '安装|Installation|Install|Setup': 15,
                '使用|Usage|How to use|Getting Started': 15,
                '示例|Examples|Demo': 10,
                '文档|Documentation|Docs': 10,
                '贡献|Contributing|Contribution': 5,
                '许可|License': 5,
                '联系|Contact|Author': 5,
                '更新|Changelog|Updates|History': 5
            }
            
            for pattern, score in sections.items():
                if re.search(pattern, content, re.IGNORECASE):
                    quality_score += score
            
            self.results['readme_quality'] = min(quality_score, max_score)
            
        except Exception as e:
            print(f"分析README时出错: {e}")
            self.results['readme_quality'] = 0
    
    def _check_code_comments(self):
        """检查代码注释率"""
        total_code_lines = 0
        total_comment_lines = 0
        
        # 分析Python文件的注释
        for root, dirs, files in os.walk(self.project_path):
            dirs[:] = [d for d in dirs if not d.startswith('.') and 
                      d not in ['node_modules', 'venv', '__pycache__', 'build', 'dist']]
            
            for file in files:
                if file.endswith('.py') and not file.startswith('.'):
                    filepath = os.path.join(root, file)
                    try:
                        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                            lines = f.readlines()
                            for line in lines:
                                stripped = line.strip()
                                if stripped and not stripped.startswith('#'):
                                    total_code_lines += 1
                                elif stripped.startswith('#'):
                                    total_comment_lines += 1
                    except:
                        pass
        
        if total_code_lines > 0:
            comment_ratio = total_comment_lines / (total_code_lines + total_comment_lines)
            # 理想注释率在10%-30%之间
            if 0.1 <= comment_ratio <= 0.3:
                comment_score = 100
            elif comment_ratio < 0.1:
                comment_score = comment_ratio * 1000  # 注释太少
            else:
                comment_score = max(50, 100 - (comment_ratio - 0.3) * 200)  # 注释过多
        else:
            comment_score = 0
        
        self.results['comment_score'] = comment_score
    
    def _calculate_score(self):
        """计算文档综合评分"""
        score = 0
        
        # 必要文档检查 (40分)
        if self.results['has_readme']:
            score += 20
        if self.results['has_license']:
            score += 10
        if self.results['has_contributing']:
            score += 5
        if self.results['has_changelog']:
            score += 5
        
        # README质量 (30分)
        score += self.results['readme_quality'] * 0.3
        
        # API文档 (15分)
        if self.results['has_api_docs']:
            score += 15
        
        # 代码注释 (15分)
        if 'comment_score' in self.results:
            score += self.results['comment_score'] * 0.15
        
        # 完整性评估
        total_possible_docs = 5  # README, LICENSE, CONTRIBUTING, CHANGELOG, API_DOCS
        existing_docs = sum([
            self.results['has_readme'],
            self.results['has_license'],
            self.results['has_contributing'],
            self.results['has_changelog'],
            self.results['has_api_docs']
        ])
        
        self.results['doc_completeness'] = (existing_docs / total_possible_docs) * 100
        self.results['documentation_score'] = min(score, 100)

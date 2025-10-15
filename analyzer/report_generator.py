"""
报告生成器
生成综合质量分析报告
"""
from datetime import datetime
from config import config

class ReportGenerator:
    """报告生成器"""
    
    def __init__(self):
        self.weights = config.ANALYSIS_WEIGHTS
        self.quality_levels = config.QUALITY_LEVELS
    
    def generate_report(self, data):
        """生成综合分析报告"""
        print("📋 开始生成报告...")
        
        # 计算综合评分
        overall_score = self._calculate_overall_score(data)
        
        # 确定质量等级
        quality_level = self._determine_quality_level(overall_score)
        
        # 生成详细评分
        detailed_scores = {
            'code_quality': data['code_quality'].get('code_quality_score', 0),
            'documentation': data['documentation'].get('documentation_score', 0),
            'activity': data['activity'].get('activity_score', 0),
            'maintainability': data['code_quality'].get('maintainability_index', 0),
            'community': self._calculate_community_score(data)
        }
        
        # 生成报告
        report = {
            'meta': {
                'project_name': data['project_name'],
                'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'report_version': '1.0.0',
                'analyzer': '红山开源平台 - 项目质量分析系统'
            },
            'summary': {
                'overall_score': round(overall_score, 1),
                'quality_level': quality_level,
                'rating_stars': self._score_to_stars(overall_score),
                'quick_summary': self._generate_quick_summary(overall_score, data)
            },
            'detailed_scores': {
                'code_quality': {
                    'score': round(detailed_scores['code_quality'], 1),
                    'weight': self.weights['code_quality'] * 100,
                    'level': self._score_to_level_name(detailed_scores['code_quality'])
                },
                'documentation': {
                    'score': round(detailed_scores['documentation'], 1),
                    'weight': self.weights['documentation'] * 100,
                    'level': self._score_to_level_name(detailed_scores['documentation'])
                },
                'activity': {
                    'score': round(detailed_scores['activity'], 1),
                    'weight': self.weights['activity'] * 100,
                    'level': self._score_to_level_name(detailed_scores['activity'])
                },
                'community': {
                    'score': round(detailed_scores['community'], 1),
                    'weight': self.weights['community'] * 100,
                    'level': self._score_to_level_name(detailed_scores['community'])
                },
                'maintainability': {
                    'score': round(detailed_scores['maintainability'], 1),
                    'weight': self.weights['maintenance'] * 100,
                    'level': self._score_to_level_name(detailed_scores['maintainability'])
                }
            },
            'code_analysis': {
                'statistics': {
                    'total_files': data['code_quality'].get('total_files', 0),
                    'total_lines': data['code_quality'].get('total_lines', 0),
                    'python_files': data['code_quality'].get('python_files', 0),
                    'javascript_files': data['code_quality'].get('javascript_files', 0),
                    'java_files': data['code_quality'].get('java_files', 0)
                },
                'quality_metrics': {
                    'maintainability_index': data['code_quality'].get('maintainability_index', 0),
                    'complexity_score': data['code_quality'].get('complexity_score', 0),
                    'code_smells_count': len(data['code_quality'].get('code_smells', []))
                },
                'issues': data['code_quality'].get('code_smells', [])[:10]
            },
            'documentation_analysis': {
                'completeness': data['documentation'].get('doc_completeness', 0),
                'readme_quality': data['documentation'].get('readme_quality', 0),
                'available_docs': {
                    'README': data['documentation'].get('has_readme', False),
                    'LICENSE': data['documentation'].get('has_license', False),
                    'CONTRIBUTING': data['documentation'].get('has_contributing', False),
                    'CHANGELOG': data['documentation'].get('has_changelog', False),
                    'API_DOCS': data['documentation'].get('has_api_docs', False)
                },
                'missing_docs': data['documentation'].get('missing_docs', [])
            },
            'activity_analysis': {
                'last_commit': data['activity'].get('last_commit_date', '未知'),
                'commit_statistics': {
                    'total': data['activity'].get('total_commits', 0),
                    'last_month': data['activity'].get('commits_last_month', 0),
                    'last_3_months': data['activity'].get('commits_last_3months', 0),
                    'last_year': data['activity'].get('commits_last_year', 0)
                },
                'contributors': data['activity'].get('contributors', 0),
                'activity_level': data['activity'].get('activity_level', 'unknown'),
                'maintenance_status': data['activity'].get('maintenance_status', 'unknown')
            },
            'ai_insights': data['ai_insights'],
            'recommendations': {
                'priority_high': self._get_high_priority_recommendations(data),
                'priority_medium': self._get_medium_priority_recommendations(data),
                'priority_low': self._get_low_priority_recommendations(data)
            }
        }
        
        print("✅ 报告生成完成")
        
        return report
    
    def _calculate_overall_score(self, data):
        """计算综合评分"""
        scores = {
            'code_quality': data['code_quality'].get('code_quality_score', 0),
            'documentation': data['documentation'].get('documentation_score', 0),
            'activity': data['activity'].get('activity_score', 0),
            'community': self._calculate_community_score(data),
            'maintenance': data['code_quality'].get('maintainability_index', 0)
        }
        
        overall = sum(scores[key] * self.weights[key] for key in scores.keys())
        
        return overall
    
    def _calculate_community_score(self, data):
        """计算社区健康度评分"""
        score = 0
        
        # 贡献者数量
        contributors = data['activity'].get('contributors', 0)
        if contributors >= 10:
            score += 40
        elif contributors >= 5:
            score += 30
        elif contributors >= 3:
            score += 20
        elif contributors >= 1:
            score += 10
        
        # 文档完整性
        doc_score = data['documentation'].get('documentation_score', 0)
        score += doc_score * 0.3
        
        # 活跃度
        activity_score = data['activity'].get('activity_score', 0)
        score += activity_score * 0.3
        
        return min(score, 100)
    
    def _determine_quality_level(self, score):
        """确定质量等级"""
        for level, info in self.quality_levels.items():
            if score >= info['min']:
                return {
                    'key': level,
                    'label': info['label'],
                    'color': info['color']
                }
        
        return {
            'key': 'poor',
            'label': '较差',
            'color': '#dc3545'
        }
    
    def _score_to_level_name(self, score):
        """将分数转换为等级名称"""
        if score >= 90:
            return '优秀'
        elif score >= 75:
            return '良好'
        elif score >= 60:
            return '中等'
        else:
            return '较差'
    
    def _score_to_stars(self, score):
        """将分数转换为星级"""
        if score >= 90:
            return 5
        elif score >= 75:
            return 4
        elif score >= 60:
            return 3
        elif score >= 40:
            return 2
        else:
            return 1
    
    def _generate_quick_summary(self, score, data):
        """生成快速摘要"""
        level = self._determine_quality_level(score)
        
        summary = f"该项目综合质量评级为{level['label']}（{score:.1f}分）。"
        
        # 添加关键信息
        total_files = data['code_quality'].get('total_files', 0)
        total_lines = data['code_quality'].get('total_lines', 0)
        contributors = data['activity'].get('contributors', 0)
        
        summary += f"项目包含{total_files}个文件，共{total_lines}行代码，"
        summary += f"有{contributors}位贡献者参与开发。"
        
        return summary
    
    def _get_high_priority_recommendations(self, data):
        """获取高优先级建议"""
        recommendations = []
        
        # 严重代码问题
        code_smells = data['code_quality'].get('code_smells', [])
        high_severity = [s for s in code_smells if s.get('severity') == 'high']
        if high_severity:
            recommendations.append("修复高严重级别的代码问题")
        
        # 缺少基本文档
        if not data['documentation'].get('has_readme'):
            recommendations.append("添加README文档，说明项目用途和使用方法")
        
        if not data['documentation'].get('has_license'):
            recommendations.append("添加开源协议声明，明确项目授权方式")
        
        # 项目长期未更新
        if data['activity'].get('maintenance_status') == 'potentially_abandoned':
            recommendations.append("项目已长期未更新，建议恢复维护或声明项目状态")
        
        return recommendations
    
    def _get_medium_priority_recommendations(self, data):
        """获取中优先级建议"""
        recommendations = []
        
        # 中等代码问题
        code_smells = data['code_quality'].get('code_smells', [])
        medium_severity = [s for s in code_smells if s.get('severity') == 'medium']
        if medium_severity:
            recommendations.append("优化代码结构，解决中等级别的代码问题")
        
        # 文档不完整
        if data['documentation'].get('doc_completeness', 0) < 60:
            recommendations.append("完善项目文档，提高文档完整性")
        
        # 缺少贡献指南
        if not data['documentation'].get('has_contributing'):
            recommendations.append("添加贡献指南，吸引更多开发者参与")
        
        # 活跃度较低
        if data['activity'].get('activity_score', 0) < 60:
            recommendations.append("提高项目活跃度，保持定期更新")
        
        return recommendations
    
    def _get_low_priority_recommendations(self, data):
        """获取低优先级建议"""
        recommendations = []
        
        # 低级别代码问题
        code_smells = data['code_quality'].get('code_smells', [])
        low_severity = [s for s in code_smells if s.get('severity') == 'low']
        if low_severity:
            recommendations.append("逐步改进代码细节，提升整体质量")
        
        # 缺少变更日志
        if not data['documentation'].get('has_changelog'):
            recommendations.append("添加变更日志，记录项目版本演进")
        
        # 缺少API文档
        if not data['documentation'].get('has_api_docs'):
            recommendations.append("添加API文档，方便用户使用")
        
        recommendations.append("建立CI/CD流程，实现自动化测试和部署")
        recommendations.append("定期进行代码审查，保持代码质量")
        
        return recommendations

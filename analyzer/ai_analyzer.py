"""
AI智能分析器
基于九格大模型生成智能分析和建议
"""
import json
import requests
from config import config

class AIAnalyzer:
    """AI智能分析器"""
    
    def __init__(self):
        self.api_key = config.JIUGE_API_KEY
        self.api_url = config.JIUGE_API_URL
    
    def generate_insights(self, analysis_data):
        """生成AI智能洞察"""
        print("🤖 开始AI智能分析...")
        
        # 准备提示词
        prompt = self._create_prompt(analysis_data)
        
        # 调用九格大模型
        try:
            insights = self._call_jiuge_api(prompt)
        except Exception as e:
            print(f"AI分析出错，使用默认分析: {e}")
            insights = self._generate_default_insights(analysis_data)
        
        print("✅ AI智能分析完成")
        
        return insights
    
    def _create_prompt(self, data):
        """创建分析提示词"""
        code_score = data['code'].get('code_quality_score', 0)
        doc_score = data['documentation'].get('documentation_score', 0)
        activity_score = data['activity'].get('activity_score', 0)
        project_name = data.get('project_name', '未知项目')
        
        prompt = f"""作为一个专业的开源项目质量分析专家，请分析以下项目的质量数据：

项目名称：{project_name}

质量数据：
1. 代码质量评分：{code_score:.1f}/100
   - 总文件数：{data['code'].get('total_files', 0)}
   - 总代码行数：{data['code'].get('total_lines', 0)}
   - Python文件数：{data['code'].get('python_files', 0)}
   - 代码问题：{len(data['code'].get('code_smells', []))}个

2. 文档质量评分：{doc_score:.1f}/100
   - 是否有README：{'是' if data['documentation'].get('has_readme') else '否'}
   - 是否有LICENSE：{'是' if data['documentation'].get('has_license') else '否'}
   - README质量：{data['documentation'].get('readme_quality', 0):.1f}/100
   - 文档完整性：{data['documentation'].get('doc_completeness', 0):.1f}%

3. 项目活跃度评分：{activity_score:.1f}/100
   - 最后提交：{data['activity'].get('last_commit_date', '未知')}
   - 总提交数：{data['activity'].get('total_commits', 0)}
   - 贡献者数：{data['activity'].get('contributors', 0)}
   - 维护状态：{data['activity'].get('maintenance_status', '未知')}

请提供以下分析：
1. 项目整体质量评价（100字以内）
2. 主要优点（3-5点，每点20字以内）
3. 存在的问题（3-5点，每点20字以内）
4. 具体改进建议（5-8条，每条具体可执行）
5. 项目适用场景和推荐指数（1-5星）

请以JSON格式返回，格式如下：
{{
  "overall_assessment": "整体评价",
  "strengths": ["优点1", "优点2", "优点3"],
  "weaknesses": ["问题1", "问题2", "问题3"],
  "recommendations": ["建议1", "建议2", "建议3", "建议4", "建议5"],
  "use_cases": "适用场景",
  "rating": 4
}}"""
        
        return prompt
    
    def _call_jiuge_api(self, prompt):
        """调用九格大模型API"""
        # 注意：这里需要根据实际的九格API文档调整请求格式
        
        # 检查API密钥
        if not self.api_key or self.api_key == 'your-api-key-here':
            print("警告：未配置九格API密钥，使用默认分析")
            return None
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }
        
        payload = {
            'model': 'jiuge-chat',  # 根据实际模型名称调整
            'messages': [
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            'temperature': 0.7,
            'max_tokens': 2000
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                # 提取AI回复内容
                content = result.get('choices', [{}])[0].get('message', {}).get('content', '')
                
                # 尝试解析JSON
                try:
                    # 提取JSON部分
                    json_start = content.find('{')
                    json_end = content.rfind('}') + 1
                    if json_start != -1 and json_end > json_start:
                        json_str = content[json_start:json_end]
                        insights = json.loads(json_str)
                        return insights
                except:
                    pass
                
                # 如果解析失败，返回原始内容
                return {'raw_response': content}
            else:
                print(f"API调用失败: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"调用九格API时出错: {e}")
            return None
    
    def _generate_default_insights(self, data):
        """生成默认的智能洞察（当AI API不可用时）"""
        code_score = data['code'].get('code_quality_score', 0)
        doc_score = data['documentation'].get('documentation_score', 0)
        activity_score = data['activity'].get('activity_score', 0)
        
        avg_score = (code_score + doc_score + activity_score) / 3
        
        # 整体评价
        if avg_score >= 80:
            overall = "该项目质量优秀，代码规范、文档完善、维护活跃，是一个高质量的开源项目。"
        elif avg_score >= 60:
            overall = "该项目质量良好，有一定的开发基础，但在某些方面还有提升空间。"
        elif avg_score >= 40:
            overall = "该项目质量中等，存在一些明显的问题，需要在多个方面进行改进。"
        else:
            overall = "该项目质量较差，存在较多问题，建议进行全面的质量提升。"
        
        # 优点
        strengths = []
        if code_score >= 70:
            strengths.append("代码质量良好，结构清晰")
        if doc_score >= 70:
            strengths.append("文档完善，易于理解和使用")
        if activity_score >= 70:
            strengths.append("项目维护活跃，持续更新")
        if data['code'].get('total_lines', 0) > 1000:
            strengths.append("项目规模适中，功能较为完整")
        if data['activity'].get('contributors', 0) > 3:
            strengths.append("有多位贡献者参与，社区活跃")
        
        if not strengths:
            strengths = ["项目已建立基本结构", "具有一定的发展潜力"]
        
        # 问题
        weaknesses = []
        if code_score < 60:
            weaknesses.append("代码质量需要提升，存在一些代码规范问题")
        if doc_score < 60:
            weaknesses.append("文档不够完善，缺少必要的说明文档")
        if activity_score < 60:
            weaknesses.append("项目活跃度较低，更新不够频繁")
        if not data['documentation'].get('has_license'):
            weaknesses.append("缺少开源协议声明")
        if data['code'].get('code_smells'):
            weaknesses.append(f"存在{len(data['code']['code_smells'])}个代码问题需要修复")
        
        if not weaknesses:
            weaknesses = ["持续关注项目质量", "保持良好的开发习惯"]
        
        # 建议
        recommendations = []
        
        if code_score < 70:
            recommendations.append("优化代码结构，遵循编码规范，提高代码可维护性")
            recommendations.append("增加单元测试，提高测试覆盖率")
        
        if not data['documentation'].get('has_readme') or data['documentation'].get('readme_quality', 0) < 60:
            recommendations.append("完善README文档，包括项目介绍、安装说明、使用示例等")
        
        if not data['documentation'].get('has_license'):
            recommendations.append("添加开源协议文件（如MIT、Apache 2.0等）")
        
        if not data['documentation'].get('has_contributing'):
            recommendations.append("添加贡献指南(CONTRIBUTING.md)，吸引更多开发者参与")
        
        if activity_score < 60:
            recommendations.append("保持定期更新，及时响应issue和PR")
            recommendations.append("增加项目的宣传推广，扩大用户和贡献者群体")
        
        if data['code'].get('code_smells'):
            recommendations.append("修复已发现的代码问题和潜在隐患")
        
        recommendations.append("建立CI/CD流程，实现自动化测试和部署")
        
        # 确保有5-8条建议
        if len(recommendations) < 5:
            recommendations.extend([
                "定期进行代码审查，保证代码质量",
                "完善项目文档和使用说明",
                "关注用户反馈，持续改进项目"
            ])
        
        # 评级
        if avg_score >= 80:
            rating = 5
        elif avg_score >= 65:
            rating = 4
        elif avg_score >= 50:
            rating = 3
        elif avg_score >= 35:
            rating = 2
        else:
            rating = 1
        
        # 适用场景
        if rating >= 4:
            use_cases = "适合生产环境使用，可以作为学习和参考的优质项目"
        elif rating >= 3:
            use_cases = "适合学习和二次开发，在改进后可用于生产环境"
        else:
            use_cases = "建议仅用于学习和实验，不推荐直接用于生产环境"
        
        return {
            'overall_assessment': overall,
            'strengths': strengths[:5],
            'weaknesses': weaknesses[:5],
            'recommendations': recommendations[:8],
            'use_cases': use_cases,
            'rating': rating
        }

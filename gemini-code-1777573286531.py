import logging
from typing import List, Dict

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class ThoughtContext:
    """定义贯穿整个生成生命周期的上下文状态"""
    def __init__(self, trigger_topic: str):
        self.topic = trigger_topic
        self.retrieved_memories: List[str] = []
        self.outline = ""
        self.draft = ""
        self.critic_feedback = ""
        self.iteration = 0
        self.max_retries = 3
        self.is_approved = False

class DigitalAvatarOrchestrator:
    def __init__(self, llm_client, vector_db_client):
        self.llm = llm_client
        self.vdb = vector_db_client
        # 预设的“本尊”人设特征，这是风格复刻的关键
        self.persona_rules = """
        风格指南：言语锋利、保持中立，拒绝情绪化的安慰和无意义的客套话。
        用最直接、精炼、甚至有些冷酷的语言进行分析。一眼洞察本质，指出底层的运作逻辑。
        严禁使用“总而言之”、“在这个快速发展的时代”等典型的AI废话。
        """

    def memory_retrieval(self, state: ThoughtContext) -> ThoughtContext:
        logging.info(f"🧠 触发 RAG：正在检索关于【{state.topic}】的个人历史认知...")
        # 实际工程：将 topic 转化为向量，从 Milvus/Pinecone 中进行 Top-K 检索
        # state.retrieved_memories = self.vdb.search(state.topic, k=5)
        state.retrieved_memories = [
            "历史语料片段1：我认为大多数人的焦虑来源于能力匹配不上贪心，而不是真正的资源匮乏。",
            "历史语料片段2：与其花费时间去讨好无效社交，不如建立物理与经济的双重隔离护城河。"
        ]
        logging.info("记忆检索完成，提取核心观点作为先验知识。")
        return state

    def planner_agent(self, state: ThoughtContext) -> ThoughtContext:
        logging.info("📝 Planner Agent 启动：构建文章骨架与逻辑走向...")
        prompt = f"""
        基于当前热点：{state.topic}
        结合过去的认知储备：{state.retrieved_memories}
        请制定一个3段式的行文大纲，要求切入点必须辛辣、直击核心利益点。
        """
        # state.outline = self.llm.generate(prompt)
        state.outline = "1. 撕开表象：分析该热点背后的利益分配逻辑。\n2. 认知对齐：为什么大众会产生错觉。\n3. 行动指南：如何从中套利或规避风险。"
        return state

    def writer_agent(self, state: ThoughtContext) -> ThoughtContext:
        logging.info(f"✍️ Writer Agent 启动：基于大纲进行风格化输出 (第 {state.iteration + 1} 轮)...")
        prompt = f"""
        大纲：{state.outline}
        人设约束：{self.persona_rules}
        历史参考风格：{state.retrieved_memories}
        上轮批评建议（如果有）：{state.critic_feedback}
        请撰写完整内容。
        """
        # state.draft = self.llm.generate(prompt)
        state.draft = "这是一篇基于上述逻辑生成的、语气冰冷且直指利益核心的文章初稿..."
        return state

    def critic_agent(self, state: ThoughtContext) -> ThoughtContext:
        logging.info("🧐 Critic Agent 启动：执行风格清洗与逻辑质检...")
        prompt = f"""
        请严苛审查以下草稿：{state.draft}
        审查标准：
        1. 是否包含多余的温情或废话？
        2. 是否违背了“{self.persona_rules}”？
        3. 逻辑是否产生了自欺欺人的漏洞？
        如果通过，仅输出"PASS"。如果不通过，详细列出修改意见。
        """
        # feedback = self.llm.generate(prompt)
        state.iteration += 1
        
        # 模拟博弈过程
        if state.iteration < 2:
            state.critic_feedback = "打回。第二段存在说教意味，且结尾使用了毫无信息量的总结性陈词。必须删掉冗余情绪，直接给出结论。"
            state.is_approved = False
            logging.warning(f"❌ 质检未通过，意见：{state.critic_feedback}")
        else:
            state.is_approved = True
            logging.info("✅ 质检通过，内容符合设定的认知与风格标准。")
            
        return state

    def generate_content(self, topic: str) -> str:
        state = ThoughtContext(topic)
        state = self.memory_retrieval(state)
        state = self.planner_agent(state)
        
        while not state.is_approved and state.iteration < state.max_retries:
            state = self.writer_agent(state)
            state = self.critic_agent(state)
            
        if not state.is_approved:
            logging.error("⚠️ 达到最大重试次数，输出降级内容，需人工介入微调。")
            
        return state.draft

# ================= 运行示例 =================
if __name__ == "__main__":
    orchestrator = DigitalAvatarOrchestrator(llm_client=None, vector_db_client=None)
    final_article = orchestrator.generate_content(topic="如何看待最近行业内的降本增效（裁员）潮")
    print("\n最终分发内容:\n", final_article)
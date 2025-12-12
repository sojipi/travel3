<template>
  <div class="app-container">
    <header class="header">
      <h1>🧳 银发族智能旅行助手</h1>
      <p>专为中老年朋友设计的温暖贴心的旅行规划伙伴</p>
    </header>

    <main class="main-content">
      <div class="tab-container">
        <button
          class="tab-button"
          :class="{ active: activeTab === 'destination' }"
          @click="activeTab = 'destination'"
        >
          🌟 目的地推荐
        </button>
        <button
          class="tab-button"
          :class="{ active: activeTab === 'itinerary' }"
          @click="activeTab = 'itinerary'"
        >
          📋 行程规划
        </button>
        <button
          class="tab-button"
          :class="{ active: activeTab === 'checklist' }"
          @click="activeTab = 'checklist'"
        >
          🎁 旅行清单
        </button>
        <button
          class="tab-button"
          :class="{ active: activeTab === 'video' }"
          @click="activeTab = 'video'"
        >
          🎥 视频制作
        </button>
      </div>

      <div class="tab-content">
        <!-- 目的地推荐 -->
        <div v-if="activeTab === 'destination'">
          <div class="form-section">
            <div class="form-group">
              <label>季节</label>
              <select v-model="destinationForm.season">
                <option value="春季">春季</option>
                <option value="夏季">夏季</option>
                <option value="秋季">秋季</option>
                <option value="冬季">冬季</option>
              </select>
            </div>
            <div class="form-group">
              <label>健康状况</label>
              <select v-model="destinationForm.health_status">
                <option value="身体健康">身体健康</option>
                <option value="有慢性病但控制良好">有慢性病但控制良好</option>
                <option value="行动不便但可独立出行">
                  行动不便但可独立出行
                </option>
              </select>
            </div>
            <div class="form-group">
              <label>预算范围</label>
              <select v-model="destinationForm.budget">
                <option value="经济实惠">经济实惠</option>
                <option value="舒适型">舒适型</option>
                <option value="豪华型">豪华型</option>
              </select>
            </div>
            <div class="form-group">
              <label>兴趣爱好（可多选）</label>
              <div class="checkbox-group">
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="避寒康养"
                    v-model="destinationForm.interests"
                  />
                  避寒康养
                </label>
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="海岛度假"
                    v-model="destinationForm.interests"
                  />
                  海岛度假
                </label>
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="文化历史"
                    v-model="destinationForm.interests"
                  />
                  文化历史
                </label>
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="温泉养生"
                    v-model="destinationForm.interests"
                  />
                  温泉养生
                </label>
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="自然风光"
                    v-model="destinationForm.interests"
                  />
                  自然风光
                </label>
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="美食体验"
                    v-model="destinationForm.interests"
                  />
                  美食体验
                </label>
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="摄影采风"
                    v-model="destinationForm.interests"
                  />
                  摄影采风
                </label>
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="休闲购物"
                    v-model="destinationForm.interests"
                  />
                  休闲购物
                </label>
              </div>
            </div>
            <button
              class="submit-button"
              @click="generateDestination"
              :disabled="loading"
            >
              {{ loading ? "生成中..." : "生成推荐" }}
            </button>
          </div>

          <div class="result-section" v-if="destinationResult">
            <h3>推荐结果</h3>
            <div class="result-content" v-html="destinationResult"></div>
          </div>
        </div>

        <!-- 行程规划 -->
        <div v-if="activeTab === 'itinerary'">
          <div class="form-section">
            <div class="form-group">
              <label>目的地</label>
              <input
                type="text"
                v-model="itineraryForm.destination"
                placeholder="请输入目的地"
              />
            </div>
            <div class="form-group">
              <label>旅行时长</label>
              <select v-model="itineraryForm.duration">
                <option value="3-5天">3-5天</option>
                <option value="一周左右">一周左右</option>
                <option value="10-15天">10-15天</option>
                <option value="15天以上">15天以上</option>
              </select>
            </div>
            <div class="form-group">
              <label>行动能力</label>
              <select v-model="itineraryForm.mobility">
                <option value="行走自如">行走自如</option>
                <option value="需要少量休息">需要少量休息</option>
                <option value="需要轮椅辅助">需要轮椅辅助</option>
              </select>
            </div>
            <div class="form-group">
              <label>健康关注点（可多选）</label>
              <div class="checkbox-group">
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="避免过度疲劳"
                    v-model="itineraryForm.health_focus"
                  />
                  避免过度疲劳
                </label>
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="饮食清淡"
                    v-model="itineraryForm.health_focus"
                  />
                  饮食清淡
                </label>
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="需要靠近医院"
                    v-model="itineraryForm.health_focus"
                  />
                  需要靠近医院
                </label>
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="避免高原地区"
                    v-model="itineraryForm.health_focus"
                  />
                  避免高原地区
                </label>
                <label class="checkbox-item">
                  <input
                    type="checkbox"
                    value="需要无障碍设施"
                    v-model="itineraryForm.health_focus"
                  />
                  需要无障碍设施
                </label>
              </div>
            </div>
            <button
              class="submit-button"
              @click="generateItinerary"
              :disabled="loading"
            >
              {{ loading ? "生成中..." : "生成行程" }}
            </button>
          </div>

          <div class="result-section" v-if="itineraryResult">
            <h3>行程规划</h3>
            <div class="result-content" v-html="itineraryResult"></div>
          </div>
        </div>

        <!-- 旅行清单 -->
        <div v-if="activeTab === 'checklist'">
          <div class="form-section">
            <div class="form-group">
              <label>出发地</label>
              <input
                type="text"
                v-model="checklistForm.origin"
                placeholder="请输入出发地"
              />
            </div>
            <div class="form-group">
              <label>目的地</label>
              <input
                type="text"
                v-model="checklistForm.destination"
                placeholder="请输入目的地"
              />
            </div>
            <div class="form-group">
              <label>旅行时长</label>
              <select v-model="checklistForm.duration">
                <option value="3-5天">3-5天</option>
                <option value="一周左右">一周左右</option>
                <option value="10-15天">10-15天</option>
                <option value="15天以上">15天以上</option>
              </select>
            </div>
            <div class="form-group">
              <label>特殊需求</label>
              <textarea
                v-model="checklistForm.special_needs"
                placeholder="请输入特殊需求（如：需要携带药物、饮食禁忌等）"
              ></textarea>
            </div>
            <button
              class="submit-button"
              @click="generateChecklist"
              :disabled="loading"
            >
              {{ loading ? "生成中..." : "生成清单" }}
            </button>
          </div>

          <div class="result-section" v-if="checklistResult">
            <h3>旅行清单</h3>
            <div class="result-content" v-html="checklistResult"></div>
          </div>
        </div>

        <!-- 视频制作 -->
        <div v-if="activeTab === 'video'">
          <div class="form-section">
            <div class="form-group">
              <label>上传图片（可多选）</label>
              <input
                type="file"
                accept="image/*"
                multiple
                @change="handleImageUpload"
              />
            </div>
            <div class="form-group">
              <label>上传音频（可选）</label>
              <input type="file" accept="audio/*" @change="handleAudioUpload" />
            </div>
            <div class="form-group">
              <label>视频尺寸</label>
              <select v-model="videoForm.size">
                <option value="720x1280">竖屏 (720x1280)</option>
                <option value="1280x720">横屏 (1280x720)</option>
              </select>
            </div>
            <button
              class="submit-button"
              @click="createVideo"
              :disabled="loading"
            >
              {{ loading ? "生成视频中..." : "生成视频" }}
            </button>
          </div>

          <div class="result-section" v-if="videoResult">
            <h3>视频生成结果</h3>
            <div class="result-content">
              <p>📝 生成的脚本：{{ videoResult.script }}</p>
              <p>📂 视频路径：{{ videoResult.video_path }}</p>
              <p>🖼️ 图片描述：{{ videoResult.image_descriptions }}</p>
            </div>
          </div>
        </div>
      </div>
    </main>

    <footer class="footer">
      <p>💡 此助手专为银发族设计，提供温暖贴心的旅行规划服务</p>
    </footer>
  </div>
</template>

<script setup>
import { ref } from "vue";

const activeTab = ref("destination");
const loading = ref(false);

// 目的地推荐表单
const destinationForm = ref({
  season: "秋季",
  health_status: "身体健康",
  budget: "舒适型",
  interests: ["避寒康养", "温泉养生"],
});
const destinationResult = ref("");

// 行程规划表单
const itineraryForm = ref({
  destination: "",
  duration: "一周左右",
  mobility: "行走自如",
  health_focus: ["避免过度疲劳", "饮食清淡", "定期休息"],
});
const itineraryResult = ref("");

// 旅行清单表单
const checklistForm = ref({
  origin: "",
  destination: "",
  duration: "一周左右",
  special_needs: "",
  itinerary_text: "",
});
const checklistResult = ref("");

// 视频制作表单
const videoForm = ref({
  size: "720x1280",
  images: [],
  audio: null,
});
const videoResult = ref(null);

// 处理图片上传
const handleImageUpload = (event) => {
  videoForm.value.images = event.target.files;
};

// 处理音频上传
const handleAudioUpload = (event) => {
  videoForm.value.audio = event.target.files[0] || null;
};

// 生成视频
const createVideo = async () => {
  if (videoForm.value.images.length === 0) {
    alert("请至少上传一张图片");
    return;
  }

  loading.value = true;
  try {
    const formData = new FormData();

    // 添加图片
    for (let i = 0; i < videoForm.value.images.length; i++) {
      formData.append("images", videoForm.value.images[i]);
    }

    // 添加音频
    if (videoForm.value.audio) {
      formData.append("audio", videoForm.value.audio);
    }

    // 添加视频尺寸参数
    const [width, height] = videoForm.value.size.split("x");
    formData.append("target_width", width);
    formData.append("target_height", height);

    const response = await fetch("http://localhost:5000/api/create-video", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();
    if (data.video_path) {
      videoResult.value = data;
    } else {
      alert("生成视频失败，请稍后重试");
    }
  } catch (error) {
    console.error("Error:", error);
    alert("网络错误，请检查后端服务是否启动");
  }
  loading.value = false;
};

// API调用函数
const generateDestination = async () => {
  loading.value = true;
  try {
    const response = await fetch(
      "http://localhost:5000/api/destination-recommendation",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(destinationForm.value),
      }
    );
    const data = await response.json();
    if (data.result) {
      destinationResult.value = data.result.replace(/\n/g, "<br>");
    } else {
      destinationResult.value = "生成失败，请稍后重试";
    }
  } catch (error) {
    console.error("Error:", error);
    destinationResult.value = "网络错误，请检查后端服务是否启动";
  }
  loading.value = false;
};

const generateItinerary = async () => {
  loading.value = true;
  try {
    const response = await fetch("http://localhost:5000/api/itinerary-plan", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(itineraryForm.value),
    });
    const data = await response.json();
    if (data.result) {
      itineraryResult.value = data.result.replace(/\n/g, "<br>");
      checklistForm.value.itinerary_text = data.result;
    } else {
      itineraryResult.value = "生成失败，请稍后重试";
    }
  } catch (error) {
    console.error("Error:", error);
    itineraryResult.value = "网络错误，请检查后端服务是否启动";
  }
  loading.value = false;
};

const generateChecklist = async () => {
  loading.value = true;
  try {
    const response = await fetch("http://localhost:5000/api/checklist", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(checklistForm.value),
    });
    const data = await response.json();
    if (data.result) {
      checklistResult.value = data.result;
    } else {
      checklistResult.value = "生成失败，请稍后重试";
    }
  } catch (error) {
    console.error("Error:", error);
    checklistResult.value = "网络错误，请检查后端服务是否启动";
  }
  loading.value = false;
};
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
}

.app-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.header {
  text-align: center;
  color: white;
  margin-bottom: 30px;
}

.header h1 {
  font-size: 2.5rem;
  margin-bottom: 10px;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
}

.header p {
  font-size: 1.1rem;
  opacity: 0.9;
}

.main-content {
  background: white;
  border-radius: 20px;
  padding: 30px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
}

.tab-container {
  display: flex;
  justify-content: space-around;
  margin-bottom: 30px;
  flex-wrap: wrap;
  gap: 10px;
}

.tab-button {
  flex: 1;
  min-width: 150px;
  padding: 15px 20px;
  font-size: 1.1rem;
  border: none;
  border-radius: 10px;
  background: #f0f0f0;
  color: #333;
  cursor: pointer;
  transition: all 0.3s ease;
  font-weight: 600;
}

.tab-button.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
}

.tab-button:hover {
  background: linear-gradient(135deg, #5568d3 0%, #6a418a 100%);
  color: white;
}

.tab-content {
  min-height: 500px;
}

.form-section {
  background: #f8f9fa;
  padding: 25px;
  border-radius: 15px;
  margin-bottom: 20px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
  color: #333;
  font-size: 1.1rem;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 12px;
  border: 2px solid #e9ecef;
  border-radius: 8px;
  font-size: 1rem;
  font-family: inherit;
  transition: border-color 0.3s ease;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-group textarea {
  resize: vertical;
  min-height: 100px;
}

.checkbox-group {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
}

.checkbox-item {
  display: flex;
  align-items: center;
  gap: 5px;
  cursor: pointer;
  font-size: 1rem;
}

.checkbox-item input[type="checkbox"] {
  width: auto;
  height: 16px;
  width: 16px;
}

.submit-button {
  width: 100%;
  padding: 15px;
  font-size: 1.2rem;
  font-weight: 600;
  border: none;
  border-radius: 10px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  cursor: pointer;
  transition: all 0.3s ease;
}

.submit-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4);
}

.submit-button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
  transform: none;
}

.result-section {
  background: #f8f9fa;
  padding: 25px;
  border-radius: 15px;
}

.result-section h3 {
  margin-bottom: 20px;
  color: #333;
  font-size: 1.5rem;
}

.result-content {
  color: #555;
  line-height: 1.8;
  font-size: 1.1rem;
  white-space: pre-wrap;
}

.footer {
  text-align: center;
  color: white;
  margin-top: 30px;
  opacity: 0.9;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .app-container {
    padding: 10px;
  }

  .header h1 {
    font-size: 2rem;
  }

  .main-content {
    padding: 20px;
  }

  .tab-container {
    flex-direction: column;
  }

  .tab-button {
    min-width: auto;
  }
}
</style>

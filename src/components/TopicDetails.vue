<template>
  <div class="full-page-container">

    <!-- Header (Restored) -->
    <div class="header">
      <div class="logo-navigations-container">
        <div class="logo">
          <img src="logo" alt="expert community" />
        </div>
        <div class="navigation">
          <a href="#" class="active">Requests</a>
          <a href="#">My Submits</a>
          <a href="#">My Drafts</a>
        </div>
      </div>
      <div class="user-actions">
        <!-- Placeholder for user info/actions -->
        <span>{{ currentUserInfo.userName }}</span>
      </div>
    </div>

    <!-- Page Content Wrapper -->
    <div class="page-content-wrapper">
      <div class="content-main-area">

        <!-- 1. Back Link & Header -->
        <div class="post-header">
          <a href="#" class="back-link">← Back</a>
          <div class="request-meta-header">
            <h1 class="post-title">{{ topic.title }}</h1>
            <div class="meta-badges">
               <span class="status-badge" :class="statusClass">{{ statusText }}</span>
               <span class="id-badge">#{{ topic.feedbackId }}</span>
            </div>
          </div>

          <div class="author-info-block">
            <div class="info-row">
               <span class="label">Creator:</span>
               <span class="value">{{ topic.creatorCn }}</span>
               <span class="date">{{ topic.createdDt }}</span>
            </div>
            <div class="info-row">
               <span class="label">Current Handler:</span>
               <span class="value highlight">{{ topic.currentHandler }}</span>
            </div>
            <div class="info-row">
               <span class="label">Responsible:</span>
               <span class="value">{{ topic.responsibleCn }}</span>
            </div>
             <div class="info-row" v-if="topic.managerCn">
               <span class="label">Manager:</span>
               <span class="value">{{ topic.managerCn }}</span>
            </div>
          </div>
        </div>

        <!-- 2. Progress Stepper (Visual) -->
        <div class="stepper-container">
           <div class="step" :class="{ active: currentStep >= 0, completed: currentStep > 0 }">
             <div class="step-circle">1</div>
             <div class="step-label">Created</div>
           </div>
           <div class="step-line" :class="{ filled: currentStep > 0 }"></div>
           <div class="step" :class="{ active: currentStep >= 1, completed: currentStep > 1 }">
             <div class="step-circle">2</div>
             <div class="step-label">Processing</div>
           </div>
           <div class="step-line" :class="{ filled: currentStep > 1 }"></div>
            <div class="step" :class="{ active: currentStep >= 2, completed: currentStep > 2 }">
             <div class="step-circle">3</div>
             <div class="step-label">Verification</div>
           </div>
           <div class="step-line" :class="{ filled: currentStep > 2 }"></div>
           <div class="step" :class="{ active: currentStep >= 3 }">
             <div class="step-circle">4</div>
             <div class="step-label">Closed</div>
           </div>
        </div>

        <!-- 3. Topic Details -->
        <div class="post-content-section">
          <h3>Description</h3>
          <div class="post-content ql-editor" v-html="topic.details"></div>
        </div>

        <!-- 4. Progress Timeline -->
        <div class="comments-section">
          <h3 class="comments-title">Progress History</h3>
          <div class="timeline-list">
            <div v-for="(item, index) in progress" :key="index" class="timeline-item">
               <div class="timeline-left">
                 <div class="timeline-avatar">{{ getInitials(item.creatorCn) }}</div>
                 <div class="timeline-line" v-if="index < progress.length - 1"></div>
               </div>
               <div class="timeline-right">
                 <div class="timeline-header">
                   <span class="timeline-author">{{ item.creatorCn }}</span>
                   <span class="timeline-action">{{ getActionName(item.nodeId) }}</span>
                   <span class="timeline-date">{{ item.createdDt }}</span>
                 </div>
                 <div class="timeline-body" v-html="item.details"></div>
               </div>
            </div>
          </div>
        </div>

      </div>

      <!-- Side Actions (Simplified) -->
      <div class="side-actions">
         <button class="action-btn"><span style="font-size:20px;">👍</span></button>
         <button class="action-btn"><span style="font-size:20px;">💬</span></button>
      </div>

    </div>

    <!-- 5. Fixed Action Bar -->
    <div class="fixed-action-bar" v-if="logicState > 0">
      <div class="action-bar-content">
         <div class="state-info">
            Current Action Required: <strong>{{ stateDescription }}</strong>
         </div>
         <div class="action-buttons">
            <!-- Logic 1: Responsible -->
            <template v-if="logicState === 1">
               <button v-if="isCurrentUserCreator" @click="openModal(5)" class="btn btn-secondary">Add Details</button>
               <template v-if="isCurrentUserHandler">
                  <button @click="openModal(1)" class="btn btn-primary">Submit Progress</button>
                  <button @click="openModal(2)" class="btn btn-success">Submit Verification</button>
               </template>
            </template>

            <!-- Logic 2: User Verification -->
            <template v-if="logicState === 2">
              <template v-if="isCurrentUserHandler">
                <button @click="openModal(6)" class="btn btn-success">Accept</button>
                <button @click="openModal(3)" class="btn btn-danger">Reject</button>
                <button @click="openModal(4)" class="btn btn-warning">Escalate</button>
              </template>
            </template>

            <!-- Logic 3: Manager -->
            <template v-if="logicState === 3">
               <button v-if="isCurrentUserCreator" @click="openModal(5)" class="btn btn-secondary">Add Details</button>
               <template v-if="isCurrentUserHandler">
                 <button @click="openModal(1)" class="btn btn-primary">Submit Progress</button>
                 <button @click="openModal(2)" class="btn btn-success">Submit Verification</button>
               </template>
            </template>

            <!-- Logic 4: Post-Manager User Verify -->
            <template v-if="logicState === 4">
              <template v-if="isCurrentUserHandler">
                 <button @click="openModal(6)" class="btn btn-success">Accept</button>
                 <button @click="openModal(3)" class="btn btn-danger">Reject</button>
              </template>
            </template>
         </div>
      </div>
    </div>

    <!-- Input Modal -->
    <div v-if="isModalOpen" class="reply-modal-overlay" @click.self="closeModal">
       <div class="reply-modal-content">
          <div class="reply-modal-header">
             <h3>{{ getActionLabel(currentActionNodeId) }}</h3>
             <button @click="closeModal" class="close-btn">×</button>
          </div>
          <div class="reply-modal-body">
             <div ref="quillEditor" class="quill-editor-container"></div>
          </div>
          <div class="reply-modal-footer">
             <button @click="closeModal" class="btn btn-text">Cancel</button>
             <button @click="submitAction" class="btn btn-primary">Submit</button>
          </div>
       </div>
    </div>

    <!-- Debug Switcher -->
    <div class="debug-switcher">
       <select v-model="debugRole" @change="updateDebugRole">
          <option value="user">User (213)</option>
          <option value="responsible">Resp (456)</option>
          <option value="manager">Mgr (789)</option>
       </select>
    </div>

  </div>
</template>

<script>
import Quill from 'quill';
import 'quill/dist/quill.snow.css';

export default {
  data() {
    return {
      // Mock Data
      topic: {
         feedbackId: 103,
         title: "Community Card Interaction",
         details: "<p>Great job! The card interaction feels smooth.</p>",
         status: "1", // 1: Processing, 2: Verify, 3: Closed
         currentHandler: "456", // Default to Responsible
         creatorCn: "abee 213",
         responsibleCn: "bee 456",
         managerCn: "cee 789",
         createdDt: "2025-11-25 18:31:01"
      },
      progress: [
         {
             feedbackProcessId: 1,
             createdDt: "2025-11-25 18:31:01",
             creatorCn: "abee 213",
             details: "Request Created",
             nodeId: "0"
         }
      ],
      currentUserInfo: {
         empNo: '213',
         userName: 'abee 213'
      },
      debugRole: 'user',
      isModalOpen: false,
      currentActionNodeId: null,
      quillInstance: null
    };
  },
  computed: {
    // Extract IDs (simplified for mock: last part of string)
    creatorId() { return this.topic.creatorCn.split(' ').pop(); },
    responsibleId() { return this.topic.responsibleCn.split(' ').pop(); },
    managerId() { return this.topic.managerCn ? this.topic.managerCn.split(' ').pop() : ''; },

    isCurrentUserHandler() {
       return this.currentUserInfo.empNo === this.topic.currentHandler;
    },
    isCurrentUserCreator() {
       return this.currentUserInfo.empNo === this.creatorId;
    },

    // Stepper State (Visual)
    currentStep() {
       // 0: Created, 1: Processing (Resp/Mgr), 2: Verifying (User), 3: Closed
       if (this.topic.status === '3') return 3; // Closed
       if (this.logicState === 2 || this.logicState === 4) return 2; // Verification
       if (this.logicState === 1 || this.logicState === 3) return 1; // Processing
       return 0;
    },

    // Core Logic State
    logicState() {
       const handler = this.topic.currentHandler;

       // Logic 1: Handler is Responsible
       if (handler === this.responsibleId) return 1;

       // Logic 3: Handler is Manager
       if (handler === this.managerId) return 3;

       // Logic 2 or 4: Handler is User
       if (handler === this.creatorId) {
          // Check if Manager has ever touched it (Escalated)
          const hasManagerAction = this.progress.some(p => {
             return p.creatorCn && p.creatorCn.includes(this.managerId); // Simplified check
          });

          if (hasManagerAction) return 4;
          return 2;
       }
       return 0;
    },

    stateDescription() {
       const map = {
          1: "Responsible Person is processing...",
          2: "Verification Required (Please Accept, Reject, or Escalate)",
          3: "Manager is processing...",
          4: "Final Verification Required (Please Accept or Reject)"
       };
       return map[this.logicState] || "Waiting...";
    },

    statusClass() {
       if (this.topic.status === '3') return 'badge-closed';
       if (this.logicState === 2 || this.logicState === 4) return 'badge-verify';
       return 'badge-processing';
    },

    statusText() {
       if (this.topic.status === '3') return 'Closed';
       if (this.logicState === 2 || this.logicState === 4) return 'Pending Verification';
       return 'In Progress';
    }
  },
  methods: {
    getInitials(name) {
       return name ? name.charAt(0).toUpperCase() : '?';
    },
    getActionName(nodeId) {
       const map = {
          '1': 'Progress Update', '2': 'Verification Submitted',
          '3': 'Rejected', '4': 'Escalated', '5': 'Details Added',
          '6': 'Accepted', '0': 'Created'
       };
       return map[nodeId] || 'Update';
    },
    getActionLabel(nodeId) {
        const map = {
            1: 'Submit Progress', 2: 'Submit Verification',
            3: 'Reject Request', 4: 'Escalate to Manager',
            5: 'Add Details', 6: 'Accept & Close'
        };
        return map[nodeId];
    },
    openModal(nodeId) {
       this.currentActionNodeId = nodeId;
       this.isModalOpen = true;
       this.$nextTick(() => {
          if (!this.quillInstance) {
             this.quillInstance = new Quill(this.$refs.quillEditor, {
                theme: 'snow',
                placeholder: 'Enter comments...'
             });
          } else {
             this.quillInstance.setContents([]);
          }
       });
    },
    closeModal() {
       this.isModalOpen = false;
       this.currentActionNodeId = null;
    },
    submitAction() {
       const content = this.quillInstance.root.innerHTML;
       const nodeId = this.currentActionNodeId;

       // Mock API Submit
       const newEntry = {
          feedbackProcessId: Date.now(),
          createdDt: new Date().toLocaleString(),
          creatorCn: this.currentUserInfo.userName,
          details: content,
          nodeId: String(nodeId)
       };
       this.progress.push(newEntry);

       // State Transition Logic (Mock)
       if (nodeId === 2) { // Submit Verify -> To User
           this.topic.currentHandler = this.creatorId;
       } else if (nodeId === 4) { // Escalate -> To Manager
           this.topic.currentHandler = this.managerId;
       } else if (nodeId === 3) { // Reject -> Back to Handler (simplified: to Responsible)
           // In real app, depends on who verified.
           // If Manager verified -> Back to Manager? Or back to Resp?
           // "always go back to the handler"
           // If Logic 4 (Manager verified) -> Back to Manager
           // If Logic 2 (Resp verified) -> Back to Resp
           const wasManager = this.progress.some(p => p.creatorCn.includes(this.managerId));
           this.topic.currentHandler = wasManager ? this.managerId : this.responsibleId;
       } else if (nodeId === 6) { // Accept -> Close
           this.topic.status = '3'; // Closed
           this.topic.currentHandler = '';
       }
       // 1 (Progress) and 5 (Details) don't change handler

       this.closeModal();
    },
    updateDebugRole() {
       const roles = {
          'user': { empNo: '213', userName: 'abee 213' },
          'responsible': { empNo: '456', userName: 'bee 456' },
          'manager': { empNo: '789', userName: 'cee 789' }
       };
       this.currentUserInfo = roles[this.debugRole];
    }
  },
  mounted() {
     // In real app, fetchPostData() here
     this.updateDebugRole(); // Init default
  }
}
</script>

<style scoped>
/* Base Layout */
.full-page-container {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background-color: #f5f7fa;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}

/* Header */
.header {
    background: #fff;
    padding: 0 20px;
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    position: fixed;
    top: 0;
    width: 100%;
    z-index: 100;
}
.logo img { height: 32px; }
.navigation { display: flex; gap: 20px; margin-left: 40px; }
.navigation a {
    text-decoration: none;
    color: #666;
    font-weight: 500;
    padding: 18px 0;
    border-bottom: 2px solid transparent;
}
.navigation a.active { color: #1890ff; border-bottom-color: #1890ff; }

/* Main Content */
.page-content-wrapper {
    margin-top: 80px;
    display: flex;
    justify-content: center;
    padding-bottom: 100px; /* For bottom bar */
}
.content-main-area {
    background: #fff;
    width: 800px;
    padding: 40px;
    border-radius: 8px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}

/* Post Header */
.back-link { text-decoration: none; color: #666; font-size: 14px; display: block; margin-bottom: 20px; }
.request-meta-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}
.post-title { font-size: 24px; margin: 0; color: #1f1f1f; }
.meta-badges { display: flex; gap: 10px; }
.status-badge { padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; }
.badge-processing { background: #e6f7ff; color: #1890ff; }
.badge-verify { background: #fffbe6; color: #faad14; }
.badge-closed { background: #f6ffed; color: #52c41a; }
.id-badge { background: #f0f0f0; color: #666; padding: 4px 8px; border-radius: 4px; font-size: 12px; }

.author-info-block {
    background: #fafafa;
    padding: 15px;
    border-radius: 6px;
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
    margin-bottom: 30px;
    font-size: 13px;
}
.info-row .label { color: #999; margin-right: 8px; }
.info-row .value { color: #333; font-weight: 500; }
.info-row .value.highlight { color: #1890ff; font-weight: 600; }
.info-row .date { color: #ccc; margin-left: 10px; font-size: 12px; }

/* Stepper */
.stepper-container {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 30px 0 50px 0;
    padding: 0 20px;
}
.step { display: flex; flex-direction: column; align-items: center; position: relative; z-index: 1; }
.step-circle {
    width: 32px; height: 32px;
    border-radius: 50%;
    background: #fff;
    border: 2px solid #e0e0e0;
    color: #999;
    display: flex;
    justify-content: center;
    align-items: center;
    font-weight: 600;
    margin-bottom: 8px;
    transition: all 0.3s;
}
.step.active .step-circle { border-color: #1890ff; color: #1890ff; }
.step.completed .step-circle { background: #1890ff; border-color: #1890ff; color: #fff; }
.step-label { font-size: 12px; color: #999; }
.step.active .step-label { color: #333; font-weight: 600; }
.step-line { flex: 1; height: 2px; background: #e0e0e0; margin: 0 10px; transform: translateY(-14px); }
.step-line.filled { background: #1890ff; }

/* Content & Timeline */
.post-content-section { margin-bottom: 40px; }
.post-content-section h3, .comments-title { font-size: 16px; color: #333; border-bottom: 2px solid #f0f0f0; padding-bottom: 10px; margin-bottom: 20px; }

.timeline-list { margin-top: 20px; }
.timeline-item { display: flex; gap: 20px; margin-bottom: 30px; }
.timeline-left { display: flex; flex-direction: column; align-items: center; width: 40px; }
.timeline-avatar {
    width: 36px; height: 36px;
    border-radius: 50%; background: #e6f7ff; color: #1890ff;
    display: flex; justify-content: center; align-items: center;
    font-weight: 600; font-size: 14px;
    border: 1px solid #91d5ff;
}
.timeline-line { flex: 1; width: 2px; background: #f0f0f0; margin-top: 10px; }
.timeline-right { flex: 1; background: #fbfbfb; border-radius: 8px; padding: 15px; border: 1px solid #f0f0f0; }
.timeline-header { margin-bottom: 8px; font-size: 12px; display: flex; justify-content: space-between; }
.timeline-author { font-weight: 600; color: #333; }
.timeline-action { color: #1890ff; background: rgba(24,144,255,0.1); padding: 2px 6px; border-radius: 4px; }
.timeline-date { color: #aaa; }
.timeline-body { font-size: 14px; color: #555; line-height: 1.5; }

/* Side Actions */
.side-actions {
    position: fixed;
    right: calc(50% - 500px); /* Adjust based on main width */
    top: 200px;
    display: flex;
    flex-direction: column;
    gap: 15px;
}
.action-btn {
    width: 50px; height: 50px;
    border-radius: 50%;
    background: #fff;
    border: 1px solid #eee;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    cursor: pointer;
    display: flex; justify-content: center; align-items: center;
    transition: transform 0.2s;
}
.action-btn:hover { transform: scale(1.05); }

/* Bottom Bar */
.fixed-action-bar {
    position: fixed;
    bottom: 0; left: 0; width: 100%;
    background: #fff;
    box-shadow: 0 -2px 10px rgba(0,0,0,0.08);
    padding: 15px 40px;
    z-index: 200;
}
.action-bar-content {
    max-width: 1200px;
    margin: 0 auto;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.state-info { font-size: 14px; color: #666; }
.action-buttons { display: flex; gap: 12px; }

.btn {
    padding: 10px 24px;
    border-radius: 4px;
    font-weight: 500;
    border: none;
    cursor: pointer;
    font-size: 14px;
    transition: all 0.2s;
}
.btn-primary { background: #1890ff; color: #fff; }
.btn-success { background: #52c41a; color: #fff; }
.btn-danger { background: #f5222d; color: #fff; }
.btn-warning { background: #faad14; color: #fff; }
.btn-secondary { background: #fff; border: 1px solid #d9d9d9; color: #333; }
.btn:hover { opacity: 0.9; transform: translateY(-1px); box-shadow: 0 2px 5px rgba(0,0,0,0.1); }

/* Modal */
.reply-modal-overlay {
    position: fixed; top: 0; left: 0; width: 100%; height: 100%;
    background: rgba(0,0,0,0.4);
    display: flex; justify-content: center; align-items: center;
    z-index: 300;
}
.reply-modal-content {
    background: #fff; width: 600px;
    border-radius: 8px; box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    display: flex; flex-direction: column;
}
.reply-modal-header {
    padding: 20px; border-bottom: 1px solid #eee;
    display: flex; justify-content: space-between; align-items: center;
}
.reply-modal-header h3 { margin: 0; font-size: 18px; }
.close-btn { background: none; border: none; font-size: 24px; cursor: pointer; color: #999; }
.reply-modal-body { padding: 20px; min-height: 200px; }
.quill-editor-container { height: 150px; }
.reply-modal-footer {
    padding: 15px 20px; border-top: 1px solid #eee;
    display: flex; justify-content: flex-end; gap: 10px; background: #fafafa;
    border-radius: 0 0 8px 8px;
}

/* Debug */
.debug-switcher { position: fixed; top: 70px; right: 20px; z-index: 9999; }
</style>

# SCREENPLAY STUDIO — MASTER SPECIFICATION FOR CLAUDE CODE

**Document:** Product Requirements + Software Requirements + Technical Design + UI/UX + AI/ML/RAG + QA + Security + Operations
**Product:** Screenplay Studio
**Target coding agent:** Claude Code
**Platform:** Web-first
**Primary input:** Original story in DOCX
**Reference intelligence:** Large, governed screenplay corpus, including sources such as IMSDb only where permitted
**Output:** Editable, professionally formatted screenplay in DOCX and PDF
**Default creative policy:** Strict story preservation; filmmaker approval for material changes.

## Executive product definition

Screenplay Studio is an AI-assisted screenplay development platform. It combines a legally governed screenplay corpus, document ingestion, screenplay parsing, machine-learning analytics, retrieval-augmented generation, original-story understanding, structured scene planning, scene-level screenplay generation, continuity validation, a professional editor, and deterministic document rendering.

RAG retrieves relevant knowledge at generation time; it does not train a model. Machine-learning analytics identify descriptive patterns; they do not establish universal filmmaking rules. Generative models produce new screenplay content under the writer's approved story constraints.

IMSDb is a potential source, not a complete global screenplay dataset and not automatically a licensed training corpus. Verify each source's terms and rights before crawling, downloading, storing, indexing, training on, or redistributing its content. Do not bypass access controls, paywalls, CAPTCHAs, or rate limits. Prefer licensed, public-domain, and explicitly authorized material. Keep private user uploads private by default.

## Instructions to Claude Code

Read this specification and the repository's existing instructions before major work. Inspect the repository, current branch, uncommitted changes, manifests, lockfiles, migrations, tests, and deployment files before modifying anything. Preserve existing work. Identify conflicts and risks. Do not implement all phases in one pass. Build small, working vertical slices. Never fabricate functionality, corpus permissions, test results, or export success. Ask before destructive or high-impact changes.

## Recommended initial stack

Frontend: Next.js, React, TypeScript, accessible component system. Backend: Python, FastAPI, Pydantic. Database: PostgreSQL. Vector retrieval: pgvector if validated. Background jobs: Redis plus Celery or a justified equivalent. Documents: python-docx, PyMuPDF, OCR when needed. Storage: private object storage. AI: provider-neutral LLM and embedding adapters. Deployment: Docker and cloud-compatible infrastructure. Validate compatibility with the actual repository before adopting or changing versions.

## Architecture boundaries

Keep separate modules for: user/workspace identity; project management; source registry and rights; raw documents; extraction; screenplay parsing; metadata and taxonomy; corpus analytics; ML model registry; embeddings and retrieval; Story Bible; scene breakdown; generation orchestration; screenplay elements; continuity; editor/versioning; exports; audit and operations.

Keep deterministic formatting, numbering, access control, schema validation, and persistence in ordinary application code. Use AI for interpretation, extraction, suggestions, and creative language generation. Treat all model outputs and retrieved documents as untrusted data until validated.

## 3,000 atomic implementation requirements

### Product and strategy

0001. **Define the user problem and measurable outcome.** Specify the responsible module and owner.
0002. **Define the user problem and measurable outcome.** Specify inputs, outputs, and validation.
0003. **Define the user problem and measurable outcome.** Specify authorization and data boundaries.
0004. **Define the user problem and measurable outcome.** Specify provenance and version metadata.
0005. **Define the user problem and measurable outcome.** Specify normal and failure behavior.
0006. **Define the user problem and measurable outcome.** Specify retry, idempotency, and recovery behavior.
0007. **Define the user problem and measurable outcome.** Specify user-visible status and feedback.
0008. **Define the user problem and measurable outcome.** Specify tests and acceptance evidence.
0009. **Define the user problem and measurable outcome.** Specify privacy and rights constraints.
0010. **Define the user problem and measurable outcome.** Specify documentation and operational support.
0011. **Define the feature boundary and explicit non-goals.** Specify the responsible module and owner.
0012. **Define the feature boundary and explicit non-goals.** Specify inputs, outputs, and validation.
0013. **Define the feature boundary and explicit non-goals.** Specify authorization and data boundaries.
0014. **Define the feature boundary and explicit non-goals.** Specify provenance and version metadata.
0015. **Define the feature boundary and explicit non-goals.** Specify normal and failure behavior.
0016. **Define the feature boundary and explicit non-goals.** Specify retry, idempotency, and recovery behavior.
0017. **Define the feature boundary and explicit non-goals.** Specify user-visible status and feedback.
0018. **Define the feature boundary and explicit non-goals.** Specify tests and acceptance evidence.
0019. **Define the feature boundary and explicit non-goals.** Specify privacy and rights constraints.
0020. **Define the feature boundary and explicit non-goals.** Specify documentation and operational support.
0021. **Define the primary persona and user journey.** Specify the responsible module and owner.
0022. **Define the primary persona and user journey.** Specify inputs, outputs, and validation.
0023. **Define the primary persona and user journey.** Specify authorization and data boundaries.
0024. **Define the primary persona and user journey.** Specify provenance and version metadata.
0025. **Define the primary persona and user journey.** Specify normal and failure behavior.
0026. **Define the primary persona and user journey.** Specify retry, idempotency, and recovery behavior.
0027. **Define the primary persona and user journey.** Specify user-visible status and feedback.
0028. **Define the primary persona and user journey.** Specify tests and acceptance evidence.
0029. **Define the primary persona and user journey.** Specify privacy and rights constraints.
0030. **Define the primary persona and user journey.** Specify documentation and operational support.
0031. **Define the owner-approved default behavior.** Specify the responsible module and owner.
0032. **Define the owner-approved default behavior.** Specify inputs, outputs, and validation.
0033. **Define the owner-approved default behavior.** Specify authorization and data boundaries.
0034. **Define the owner-approved default behavior.** Specify provenance and version metadata.
0035. **Define the owner-approved default behavior.** Specify normal and failure behavior.
0036. **Define the owner-approved default behavior.** Specify retry, idempotency, and recovery behavior.
0037. **Define the owner-approved default behavior.** Specify user-visible status and feedback.
0038. **Define the owner-approved default behavior.** Specify tests and acceptance evidence.
0039. **Define the owner-approved default behavior.** Specify privacy and rights constraints.
0040. **Define the owner-approved default behavior.** Specify documentation and operational support.
0041. **Define failure states and recovery paths.** Specify the responsible module and owner.
0042. **Define failure states and recovery paths.** Specify inputs, outputs, and validation.
0043. **Define failure states and recovery paths.** Specify authorization and data boundaries.
0044. **Define failure states and recovery paths.** Specify provenance and version metadata.
0045. **Define failure states and recovery paths.** Specify normal and failure behavior.
0046. **Define failure states and recovery paths.** Specify retry, idempotency, and recovery behavior.
0047. **Define failure states and recovery paths.** Specify user-visible status and feedback.
0048. **Define failure states and recovery paths.** Specify tests and acceptance evidence.
0049. **Define failure states and recovery paths.** Specify privacy and rights constraints.
0050. **Define failure states and recovery paths.** Specify documentation and operational support.
0051. **Define acceptance criteria before implementation.** Specify the responsible module and owner.
0052. **Define acceptance criteria before implementation.** Specify inputs, outputs, and validation.
0053. **Define acceptance criteria before implementation.** Specify authorization and data boundaries.
0054. **Define acceptance criteria before implementation.** Specify provenance and version metadata.
0055. **Define acceptance criteria before implementation.** Specify normal and failure behavior.
0056. **Define acceptance criteria before implementation.** Specify retry, idempotency, and recovery behavior.
0057. **Define acceptance criteria before implementation.** Specify user-visible status and feedback.
0058. **Define acceptance criteria before implementation.** Specify tests and acceptance evidence.
0059. **Define acceptance criteria before implementation.** Specify privacy and rights constraints.
0060. **Define acceptance criteria before implementation.** Specify documentation and operational support.
0061. **Record assumptions and unresolved decisions.** Specify the responsible module and owner.
0062. **Record assumptions and unresolved decisions.** Specify inputs, outputs, and validation.
0063. **Record assumptions and unresolved decisions.** Specify authorization and data boundaries.
0064. **Record assumptions and unresolved decisions.** Specify provenance and version metadata.
0065. **Record assumptions and unresolved decisions.** Specify normal and failure behavior.
0066. **Record assumptions and unresolved decisions.** Specify retry, idempotency, and recovery behavior.
0067. **Record assumptions and unresolved decisions.** Specify user-visible status and feedback.
0068. **Record assumptions and unresolved decisions.** Specify tests and acceptance evidence.
0069. **Record assumptions and unresolved decisions.** Specify privacy and rights constraints.
0070. **Record assumptions and unresolved decisions.** Specify documentation and operational support.
0071. **Record dependencies and downstream impact.** Specify the responsible module and owner.
0072. **Record dependencies and downstream impact.** Specify inputs, outputs, and validation.
0073. **Record dependencies and downstream impact.** Specify authorization and data boundaries.
0074. **Record dependencies and downstream impact.** Specify provenance and version metadata.
0075. **Record dependencies and downstream impact.** Specify normal and failure behavior.
0076. **Record dependencies and downstream impact.** Specify retry, idempotency, and recovery behavior.
0077. **Record dependencies and downstream impact.** Specify user-visible status and feedback.
0078. **Record dependencies and downstream impact.** Specify tests and acceptance evidence.
0079. **Record dependencies and downstream impact.** Specify privacy and rights constraints.
0080. **Record dependencies and downstream impact.** Specify documentation and operational support.
0081. **Define telemetry without collecting unnecessary creative content.** Specify the responsible module and owner.
0082. **Define telemetry without collecting unnecessary creative content.** Specify inputs, outputs, and validation.
0083. **Define telemetry without collecting unnecessary creative content.** Specify authorization and data boundaries.
0084. **Define telemetry without collecting unnecessary creative content.** Specify provenance and version metadata.
0085. **Define telemetry without collecting unnecessary creative content.** Specify normal and failure behavior.
0086. **Define telemetry without collecting unnecessary creative content.** Specify retry, idempotency, and recovery behavior.
0087. **Define telemetry without collecting unnecessary creative content.** Specify user-visible status and feedback.
0088. **Define telemetry without collecting unnecessary creative content.** Specify tests and acceptance evidence.
0089. **Define telemetry without collecting unnecessary creative content.** Specify privacy and rights constraints.
0090. **Define telemetry without collecting unnecessary creative content.** Specify documentation and operational support.
0091. **Add a product review checklist.** Specify the responsible module and owner.
0092. **Add a product review checklist.** Specify inputs, outputs, and validation.
0093. **Add a product review checklist.** Specify authorization and data boundaries.
0094. **Add a product review checklist.** Specify provenance and version metadata.
0095. **Add a product review checklist.** Specify normal and failure behavior.
0096. **Add a product review checklist.** Specify retry, idempotency, and recovery behavior.
0097. **Add a product review checklist.** Specify user-visible status and feedback.
0098. **Add a product review checklist.** Specify tests and acceptance evidence.
0099. **Add a product review checklist.** Specify privacy and rights constraints.
0100. **Add a product review checklist.** Specify documentation and operational support.

### User experience

0101. **Define page purpose and primary action.** Specify the responsible module and owner.
0102. **Define page purpose and primary action.** Specify inputs, outputs, and validation.
0103. **Define page purpose and primary action.** Specify authorization and data boundaries.
0104. **Define page purpose and primary action.** Specify provenance and version metadata.
0105. **Define page purpose and primary action.** Specify normal and failure behavior.
0106. **Define page purpose and primary action.** Specify retry, idempotency, and recovery behavior.
0107. **Define page purpose and primary action.** Specify user-visible status and feedback.
0108. **Define page purpose and primary action.** Specify tests and acceptance evidence.
0109. **Define page purpose and primary action.** Specify privacy and rights constraints.
0110. **Define page purpose and primary action.** Specify documentation and operational support.
0111. **Define navigation entry and exit points.** Specify the responsible module and owner.
0112. **Define navigation entry and exit points.** Specify inputs, outputs, and validation.
0113. **Define navigation entry and exit points.** Specify authorization and data boundaries.
0114. **Define navigation entry and exit points.** Specify provenance and version metadata.
0115. **Define navigation entry and exit points.** Specify normal and failure behavior.
0116. **Define navigation entry and exit points.** Specify retry, idempotency, and recovery behavior.
0117. **Define navigation entry and exit points.** Specify user-visible status and feedback.
0118. **Define navigation entry and exit points.** Specify tests and acceptance evidence.
0119. **Define navigation entry and exit points.** Specify privacy and rights constraints.
0120. **Define navigation entry and exit points.** Specify documentation and operational support.
0121. **Define loading, empty, success, and error states.** Specify the responsible module and owner.
0122. **Define loading, empty, success, and error states.** Specify inputs, outputs, and validation.
0123. **Define loading, empty, success, and error states.** Specify authorization and data boundaries.
0124. **Define loading, empty, success, and error states.** Specify provenance and version metadata.
0125. **Define loading, empty, success, and error states.** Specify normal and failure behavior.
0126. **Define loading, empty, success, and error states.** Specify retry, idempotency, and recovery behavior.
0127. **Define loading, empty, success, and error states.** Specify user-visible status and feedback.
0128. **Define loading, empty, success, and error states.** Specify tests and acceptance evidence.
0129. **Define loading, empty, success, and error states.** Specify privacy and rights constraints.
0130. **Define loading, empty, success, and error states.** Specify documentation and operational support.
0131. **Define keyboard interaction and focus order.** Specify the responsible module and owner.
0132. **Define keyboard interaction and focus order.** Specify inputs, outputs, and validation.
0133. **Define keyboard interaction and focus order.** Specify authorization and data boundaries.
0134. **Define keyboard interaction and focus order.** Specify provenance and version metadata.
0135. **Define keyboard interaction and focus order.** Specify normal and failure behavior.
0136. **Define keyboard interaction and focus order.** Specify retry, idempotency, and recovery behavior.
0137. **Define keyboard interaction and focus order.** Specify user-visible status and feedback.
0138. **Define keyboard interaction and focus order.** Specify tests and acceptance evidence.
0139. **Define keyboard interaction and focus order.** Specify privacy and rights constraints.
0140. **Define keyboard interaction and focus order.** Specify documentation and operational support.
0141. **Define responsive behavior at supported widths.** Specify the responsible module and owner.
0142. **Define responsive behavior at supported widths.** Specify inputs, outputs, and validation.
0143. **Define responsive behavior at supported widths.** Specify authorization and data boundaries.
0144. **Define responsive behavior at supported widths.** Specify provenance and version metadata.
0145. **Define responsive behavior at supported widths.** Specify normal and failure behavior.
0146. **Define responsive behavior at supported widths.** Specify retry, idempotency, and recovery behavior.
0147. **Define responsive behavior at supported widths.** Specify user-visible status and feedback.
0148. **Define responsive behavior at supported widths.** Specify tests and acceptance evidence.
0149. **Define responsive behavior at supported widths.** Specify privacy and rights constraints.
0150. **Define responsive behavior at supported widths.** Specify documentation and operational support.
0151. **Define accessible labels and screen-reader descriptions.** Specify the responsible module and owner.
0152. **Define accessible labels and screen-reader descriptions.** Specify inputs, outputs, and validation.
0153. **Define accessible labels and screen-reader descriptions.** Specify authorization and data boundaries.
0154. **Define accessible labels and screen-reader descriptions.** Specify provenance and version metadata.
0155. **Define accessible labels and screen-reader descriptions.** Specify normal and failure behavior.
0156. **Define accessible labels and screen-reader descriptions.** Specify retry, idempotency, and recovery behavior.
0157. **Define accessible labels and screen-reader descriptions.** Specify user-visible status and feedback.
0158. **Define accessible labels and screen-reader descriptions.** Specify tests and acceptance evidence.
0159. **Define accessible labels and screen-reader descriptions.** Specify privacy and rights constraints.
0160. **Define accessible labels and screen-reader descriptions.** Specify documentation and operational support.
0161. **Define destructive-action confirmation.** Specify the responsible module and owner.
0162. **Define destructive-action confirmation.** Specify inputs, outputs, and validation.
0163. **Define destructive-action confirmation.** Specify authorization and data boundaries.
0164. **Define destructive-action confirmation.** Specify provenance and version metadata.
0165. **Define destructive-action confirmation.** Specify normal and failure behavior.
0166. **Define destructive-action confirmation.** Specify retry, idempotency, and recovery behavior.
0167. **Define destructive-action confirmation.** Specify user-visible status and feedback.
0168. **Define destructive-action confirmation.** Specify tests and acceptance evidence.
0169. **Define destructive-action confirmation.** Specify privacy and rights constraints.
0170. **Define destructive-action confirmation.** Specify documentation and operational support.
0171. **Define autosave and unsaved-change behavior.** Specify the responsible module and owner.
0172. **Define autosave and unsaved-change behavior.** Specify inputs, outputs, and validation.
0173. **Define autosave and unsaved-change behavior.** Specify authorization and data boundaries.
0174. **Define autosave and unsaved-change behavior.** Specify provenance and version metadata.
0175. **Define autosave and unsaved-change behavior.** Specify normal and failure behavior.
0176. **Define autosave and unsaved-change behavior.** Specify retry, idempotency, and recovery behavior.
0177. **Define autosave and unsaved-change behavior.** Specify user-visible status and feedback.
0178. **Define autosave and unsaved-change behavior.** Specify tests and acceptance evidence.
0179. **Define autosave and unsaved-change behavior.** Specify privacy and rights constraints.
0180. **Define autosave and unsaved-change behavior.** Specify documentation and operational support.
0181. **Define contextual help and terminology.** Specify the responsible module and owner.
0182. **Define contextual help and terminology.** Specify inputs, outputs, and validation.
0183. **Define contextual help and terminology.** Specify authorization and data boundaries.
0184. **Define contextual help and terminology.** Specify provenance and version metadata.
0185. **Define contextual help and terminology.** Specify normal and failure behavior.
0186. **Define contextual help and terminology.** Specify retry, idempotency, and recovery behavior.
0187. **Define contextual help and terminology.** Specify user-visible status and feedback.
0188. **Define contextual help and terminology.** Specify tests and acceptance evidence.
0189. **Define contextual help and terminology.** Specify privacy and rights constraints.
0190. **Define contextual help and terminology.** Specify documentation and operational support.
0191. **Add visual and interaction regression tests.** Specify the responsible module and owner.
0192. **Add visual and interaction regression tests.** Specify inputs, outputs, and validation.
0193. **Add visual and interaction regression tests.** Specify authorization and data boundaries.
0194. **Add visual and interaction regression tests.** Specify provenance and version metadata.
0195. **Add visual and interaction regression tests.** Specify normal and failure behavior.
0196. **Add visual and interaction regression tests.** Specify retry, idempotency, and recovery behavior.
0197. **Add visual and interaction regression tests.** Specify user-visible status and feedback.
0198. **Add visual and interaction regression tests.** Specify tests and acceptance evidence.
0199. **Add visual and interaction regression tests.** Specify privacy and rights constraints.
0200. **Add visual and interaction regression tests.** Specify documentation and operational support.

### Corpus governance

0201. **Register the source and its owner.** Specify the responsible module and owner.
0202. **Register the source and its owner.** Specify inputs, outputs, and validation.
0203. **Register the source and its owner.** Specify authorization and data boundaries.
0204. **Register the source and its owner.** Specify provenance and version metadata.
0205. **Register the source and its owner.** Specify normal and failure behavior.
0206. **Register the source and its owner.** Specify retry, idempotency, and recovery behavior.
0207. **Register the source and its owner.** Specify user-visible status and feedback.
0208. **Register the source and its owner.** Specify tests and acceptance evidence.
0209. **Register the source and its owner.** Specify privacy and rights constraints.
0210. **Register the source and its owner.** Specify documentation and operational support.
0211. **Record source terms and review date.** Specify the responsible module and owner.
0212. **Record source terms and review date.** Specify inputs, outputs, and validation.
0213. **Record source terms and review date.** Specify authorization and data boundaries.
0214. **Record source terms and review date.** Specify provenance and version metadata.
0215. **Record source terms and review date.** Specify normal and failure behavior.
0216. **Record source terms and review date.** Specify retry, idempotency, and recovery behavior.
0217. **Record source terms and review date.** Specify user-visible status and feedback.
0218. **Record source terms and review date.** Specify tests and acceptance evidence.
0219. **Record source terms and review date.** Specify privacy and rights constraints.
0220. **Record source terms and review date.** Specify documentation and operational support.
0221. **Record permission to download or receive the material.** Specify the responsible module and owner.
0222. **Record permission to download or receive the material.** Specify inputs, outputs, and validation.
0223. **Record permission to download or receive the material.** Specify authorization and data boundaries.
0224. **Record permission to download or receive the material.** Specify provenance and version metadata.
0225. **Record permission to download or receive the material.** Specify normal and failure behavior.
0226. **Record permission to download or receive the material.** Specify retry, idempotency, and recovery behavior.
0227. **Record permission to download or receive the material.** Specify user-visible status and feedback.
0228. **Record permission to download or receive the material.** Specify tests and acceptance evidence.
0229. **Record permission to download or receive the material.** Specify privacy and rights constraints.
0230. **Record permission to download or receive the material.** Specify documentation and operational support.
0231. **Record permission to store raw documents.** Specify the responsible module and owner.
0232. **Record permission to store raw documents.** Specify inputs, outputs, and validation.
0233. **Record permission to store raw documents.** Specify authorization and data boundaries.
0234. **Record permission to store raw documents.** Specify provenance and version metadata.
0235. **Record permission to store raw documents.** Specify normal and failure behavior.
0236. **Record permission to store raw documents.** Specify retry, idempotency, and recovery behavior.
0237. **Record permission to store raw documents.** Specify user-visible status and feedback.
0238. **Record permission to store raw documents.** Specify tests and acceptance evidence.
0239. **Record permission to store raw documents.** Specify privacy and rights constraints.
0240. **Record permission to store raw documents.** Specify documentation and operational support.
0241. **Record permission to extract and index text.** Specify the responsible module and owner.
0242. **Record permission to extract and index text.** Specify inputs, outputs, and validation.
0243. **Record permission to extract and index text.** Specify authorization and data boundaries.
0244. **Record permission to extract and index text.** Specify provenance and version metadata.
0245. **Record permission to extract and index text.** Specify normal and failure behavior.
0246. **Record permission to extract and index text.** Specify retry, idempotency, and recovery behavior.
0247. **Record permission to extract and index text.** Specify user-visible status and feedback.
0248. **Record permission to extract and index text.** Specify tests and acceptance evidence.
0249. **Record permission to extract and index text.** Specify privacy and rights constraints.
0250. **Record permission to extract and index text.** Specify documentation and operational support.
0251. **Record permission to create embeddings.** Specify the responsible module and owner.
0252. **Record permission to create embeddings.** Specify inputs, outputs, and validation.
0253. **Record permission to create embeddings.** Specify authorization and data boundaries.
0254. **Record permission to create embeddings.** Specify provenance and version metadata.
0255. **Record permission to create embeddings.** Specify normal and failure behavior.
0256. **Record permission to create embeddings.** Specify retry, idempotency, and recovery behavior.
0257. **Record permission to create embeddings.** Specify user-visible status and feedback.
0258. **Record permission to create embeddings.** Specify tests and acceptance evidence.
0259. **Record permission to create embeddings.** Specify privacy and rights constraints.
0260. **Record permission to create embeddings.** Specify documentation and operational support.
0261. **Record permission to perform statistical analysis.** Specify the responsible module and owner.
0262. **Record permission to perform statistical analysis.** Specify inputs, outputs, and validation.
0263. **Record permission to perform statistical analysis.** Specify authorization and data boundaries.
0264. **Record permission to perform statistical analysis.** Specify provenance and version metadata.
0265. **Record permission to perform statistical analysis.** Specify normal and failure behavior.
0266. **Record permission to perform statistical analysis.** Specify retry, idempotency, and recovery behavior.
0267. **Record permission to perform statistical analysis.** Specify user-visible status and feedback.
0268. **Record permission to perform statistical analysis.** Specify tests and acceptance evidence.
0269. **Record permission to perform statistical analysis.** Specify privacy and rights constraints.
0270. **Record permission to perform statistical analysis.** Specify documentation and operational support.
0271. **Record permission to train or fine-tune models.** Specify the responsible module and owner.
0272. **Record permission to train or fine-tune models.** Specify inputs, outputs, and validation.
0273. **Record permission to train or fine-tune models.** Specify authorization and data boundaries.
0274. **Record permission to train or fine-tune models.** Specify provenance and version metadata.
0275. **Record permission to train or fine-tune models.** Specify normal and failure behavior.
0276. **Record permission to train or fine-tune models.** Specify retry, idempotency, and recovery behavior.
0277. **Record permission to train or fine-tune models.** Specify user-visible status and feedback.
0278. **Record permission to train or fine-tune models.** Specify tests and acceptance evidence.
0279. **Record permission to train or fine-tune models.** Specify privacy and rights constraints.
0280. **Record permission to train or fine-tune models.** Specify documentation and operational support.
0281. **Record redistribution and excerpt restrictions.** Specify the responsible module and owner.
0282. **Record redistribution and excerpt restrictions.** Specify inputs, outputs, and validation.
0283. **Record redistribution and excerpt restrictions.** Specify authorization and data boundaries.
0284. **Record redistribution and excerpt restrictions.** Specify provenance and version metadata.
0285. **Record redistribution and excerpt restrictions.** Specify normal and failure behavior.
0286. **Record redistribution and excerpt restrictions.** Specify retry, idempotency, and recovery behavior.
0287. **Record redistribution and excerpt restrictions.** Specify user-visible status and feedback.
0288. **Record redistribution and excerpt restrictions.** Specify tests and acceptance evidence.
0289. **Record redistribution and excerpt restrictions.** Specify privacy and rights constraints.
0290. **Record redistribution and excerpt restrictions.** Specify documentation and operational support.
0291. **Define takedown and deletion propagation.** Specify the responsible module and owner.
0292. **Define takedown and deletion propagation.** Specify inputs, outputs, and validation.
0293. **Define takedown and deletion propagation.** Specify authorization and data boundaries.
0294. **Define takedown and deletion propagation.** Specify provenance and version metadata.
0295. **Define takedown and deletion propagation.** Specify normal and failure behavior.
0296. **Define takedown and deletion propagation.** Specify retry, idempotency, and recovery behavior.
0297. **Define takedown and deletion propagation.** Specify user-visible status and feedback.
0298. **Define takedown and deletion propagation.** Specify tests and acceptance evidence.
0299. **Define takedown and deletion propagation.** Specify privacy and rights constraints.
0300. **Define takedown and deletion propagation.** Specify documentation and operational support.

### Document ingestion

0301. **Validate file signatures and MIME types.** Specify the responsible module and owner.
0302. **Validate file signatures and MIME types.** Specify inputs, outputs, and validation.
0303. **Validate file signatures and MIME types.** Specify authorization and data boundaries.
0304. **Validate file signatures and MIME types.** Specify provenance and version metadata.
0305. **Validate file signatures and MIME types.** Specify normal and failure behavior.
0306. **Validate file signatures and MIME types.** Specify retry, idempotency, and recovery behavior.
0307. **Validate file signatures and MIME types.** Specify user-visible status and feedback.
0308. **Validate file signatures and MIME types.** Specify tests and acceptance evidence.
0309. **Validate file signatures and MIME types.** Specify privacy and rights constraints.
0310. **Validate file signatures and MIME types.** Specify documentation and operational support.
0311. **Enforce configurable file-size and page limits.** Specify the responsible module and owner.
0312. **Enforce configurable file-size and page limits.** Specify inputs, outputs, and validation.
0313. **Enforce configurable file-size and page limits.** Specify authorization and data boundaries.
0314. **Enforce configurable file-size and page limits.** Specify provenance and version metadata.
0315. **Enforce configurable file-size and page limits.** Specify normal and failure behavior.
0316. **Enforce configurable file-size and page limits.** Specify retry, idempotency, and recovery behavior.
0317. **Enforce configurable file-size and page limits.** Specify user-visible status and feedback.
0318. **Enforce configurable file-size and page limits.** Specify tests and acceptance evidence.
0319. **Enforce configurable file-size and page limits.** Specify privacy and rights constraints.
0320. **Enforce configurable file-size and page limits.** Specify documentation and operational support.
0321. **Compute a cryptographic checksum.** Specify the responsible module and owner.
0322. **Compute a cryptographic checksum.** Specify inputs, outputs, and validation.
0323. **Compute a cryptographic checksum.** Specify authorization and data boundaries.
0324. **Compute a cryptographic checksum.** Specify provenance and version metadata.
0325. **Compute a cryptographic checksum.** Specify normal and failure behavior.
0326. **Compute a cryptographic checksum.** Specify retry, idempotency, and recovery behavior.
0327. **Compute a cryptographic checksum.** Specify user-visible status and feedback.
0328. **Compute a cryptographic checksum.** Specify tests and acceptance evidence.
0329. **Compute a cryptographic checksum.** Specify privacy and rights constraints.
0330. **Compute a cryptographic checksum.** Specify documentation and operational support.
0331. **Preserve the original immutable file.** Specify the responsible module and owner.
0332. **Preserve the original immutable file.** Specify inputs, outputs, and validation.
0333. **Preserve the original immutable file.** Specify authorization and data boundaries.
0334. **Preserve the original immutable file.** Specify provenance and version metadata.
0335. **Preserve the original immutable file.** Specify normal and failure behavior.
0336. **Preserve the original immutable file.** Specify retry, idempotency, and recovery behavior.
0337. **Preserve the original immutable file.** Specify user-visible status and feedback.
0338. **Preserve the original immutable file.** Specify tests and acceptance evidence.
0339. **Preserve the original immutable file.** Specify privacy and rights constraints.
0340. **Preserve the original immutable file.** Specify documentation and operational support.
0341. **Extract text while preserving reading order.** Specify the responsible module and owner.
0342. **Extract text while preserving reading order.** Specify inputs, outputs, and validation.
0343. **Extract text while preserving reading order.** Specify authorization and data boundaries.
0344. **Extract text while preserving reading order.** Specify provenance and version metadata.
0345. **Extract text while preserving reading order.** Specify normal and failure behavior.
0346. **Extract text while preserving reading order.** Specify retry, idempotency, and recovery behavior.
0347. **Extract text while preserving reading order.** Specify user-visible status and feedback.
0348. **Extract text while preserving reading order.** Specify tests and acceptance evidence.
0349. **Extract text while preserving reading order.** Specify privacy and rights constraints.
0350. **Extract text while preserving reading order.** Specify documentation and operational support.
0351. **Preserve page and paragraph provenance.** Specify the responsible module and owner.
0352. **Preserve page and paragraph provenance.** Specify inputs, outputs, and validation.
0353. **Preserve page and paragraph provenance.** Specify authorization and data boundaries.
0354. **Preserve page and paragraph provenance.** Specify provenance and version metadata.
0355. **Preserve page and paragraph provenance.** Specify normal and failure behavior.
0356. **Preserve page and paragraph provenance.** Specify retry, idempotency, and recovery behavior.
0357. **Preserve page and paragraph provenance.** Specify user-visible status and feedback.
0358. **Preserve page and paragraph provenance.** Specify tests and acceptance evidence.
0359. **Preserve page and paragraph provenance.** Specify privacy and rights constraints.
0360. **Preserve page and paragraph provenance.** Specify documentation and operational support.
0361. **Detect scanned pages and route to OCR.** Specify the responsible module and owner.
0362. **Detect scanned pages and route to OCR.** Specify inputs, outputs, and validation.
0363. **Detect scanned pages and route to OCR.** Specify authorization and data boundaries.
0364. **Detect scanned pages and route to OCR.** Specify provenance and version metadata.
0365. **Detect scanned pages and route to OCR.** Specify normal and failure behavior.
0366. **Detect scanned pages and route to OCR.** Specify retry, idempotency, and recovery behavior.
0367. **Detect scanned pages and route to OCR.** Specify user-visible status and feedback.
0368. **Detect scanned pages and route to OCR.** Specify tests and acceptance evidence.
0369. **Detect scanned pages and route to OCR.** Specify privacy and rights constraints.
0370. **Detect scanned pages and route to OCR.** Specify documentation and operational support.
0371. **Preserve OCR confidence and warnings.** Specify the responsible module and owner.
0372. **Preserve OCR confidence and warnings.** Specify inputs, outputs, and validation.
0373. **Preserve OCR confidence and warnings.** Specify authorization and data boundaries.
0374. **Preserve OCR confidence and warnings.** Specify provenance and version metadata.
0375. **Preserve OCR confidence and warnings.** Specify normal and failure behavior.
0376. **Preserve OCR confidence and warnings.** Specify retry, idempotency, and recovery behavior.
0377. **Preserve OCR confidence and warnings.** Specify user-visible status and feedback.
0378. **Preserve OCR confidence and warnings.** Specify tests and acceptance evidence.
0379. **Preserve OCR confidence and warnings.** Specify privacy and rights constraints.
0380. **Preserve OCR confidence and warnings.** Specify documentation and operational support.
0381. **Detect malformed, encrypted, or incomplete files.** Specify the responsible module and owner.
0382. **Detect malformed, encrypted, or incomplete files.** Specify inputs, outputs, and validation.
0383. **Detect malformed, encrypted, or incomplete files.** Specify authorization and data boundaries.
0384. **Detect malformed, encrypted, or incomplete files.** Specify provenance and version metadata.
0385. **Detect malformed, encrypted, or incomplete files.** Specify normal and failure behavior.
0386. **Detect malformed, encrypted, or incomplete files.** Specify retry, idempotency, and recovery behavior.
0387. **Detect malformed, encrypted, or incomplete files.** Specify user-visible status and feedback.
0388. **Detect malformed, encrypted, or incomplete files.** Specify tests and acceptance evidence.
0389. **Detect malformed, encrypted, or incomplete files.** Specify privacy and rights constraints.
0390. **Detect malformed, encrypted, or incomplete files.** Specify documentation and operational support.
0391. **Make ingestion idempotent and restartable.** Specify the responsible module and owner.
0392. **Make ingestion idempotent and restartable.** Specify inputs, outputs, and validation.
0393. **Make ingestion idempotent and restartable.** Specify authorization and data boundaries.
0394. **Make ingestion idempotent and restartable.** Specify provenance and version metadata.
0395. **Make ingestion idempotent and restartable.** Specify normal and failure behavior.
0396. **Make ingestion idempotent and restartable.** Specify retry, idempotency, and recovery behavior.
0397. **Make ingestion idempotent and restartable.** Specify user-visible status and feedback.
0398. **Make ingestion idempotent and restartable.** Specify tests and acceptance evidence.
0399. **Make ingestion idempotent and restartable.** Specify privacy and rights constraints.
0400. **Make ingestion idempotent and restartable.** Specify documentation and operational support.

### Screenplay parsing

0401. **Detect scene headings using layout and contextual evidence.** Specify the responsible module and owner.
0402. **Detect scene headings using layout and contextual evidence.** Specify inputs, outputs, and validation.
0403. **Detect scene headings using layout and contextual evidence.** Specify authorization and data boundaries.
0404. **Detect scene headings using layout and contextual evidence.** Specify provenance and version metadata.
0405. **Detect scene headings using layout and contextual evidence.** Specify normal and failure behavior.
0406. **Detect scene headings using layout and contextual evidence.** Specify retry, idempotency, and recovery behavior.
0407. **Detect scene headings using layout and contextual evidence.** Specify user-visible status and feedback.
0408. **Detect scene headings using layout and contextual evidence.** Specify tests and acceptance evidence.
0409. **Detect scene headings using layout and contextual evidence.** Specify privacy and rights constraints.
0410. **Detect scene headings using layout and contextual evidence.** Specify documentation and operational support.
0411. **Detect action paragraphs.** Specify the responsible module and owner.
0412. **Detect action paragraphs.** Specify inputs, outputs, and validation.
0413. **Detect action paragraphs.** Specify authorization and data boundaries.
0414. **Detect action paragraphs.** Specify provenance and version metadata.
0415. **Detect action paragraphs.** Specify normal and failure behavior.
0416. **Detect action paragraphs.** Specify retry, idempotency, and recovery behavior.
0417. **Detect action paragraphs.** Specify user-visible status and feedback.
0418. **Detect action paragraphs.** Specify tests and acceptance evidence.
0419. **Detect action paragraphs.** Specify privacy and rights constraints.
0420. **Detect action paragraphs.** Specify documentation and operational support.
0421. **Detect character cues.** Specify the responsible module and owner.
0422. **Detect character cues.** Specify inputs, outputs, and validation.
0423. **Detect character cues.** Specify authorization and data boundaries.
0424. **Detect character cues.** Specify provenance and version metadata.
0425. **Detect character cues.** Specify normal and failure behavior.
0426. **Detect character cues.** Specify retry, idempotency, and recovery behavior.
0427. **Detect character cues.** Specify user-visible status and feedback.
0428. **Detect character cues.** Specify tests and acceptance evidence.
0429. **Detect character cues.** Specify privacy and rights constraints.
0430. **Detect character cues.** Specify documentation and operational support.
0431. **Detect dialogue blocks.** Specify the responsible module and owner.
0432. **Detect dialogue blocks.** Specify inputs, outputs, and validation.
0433. **Detect dialogue blocks.** Specify authorization and data boundaries.
0434. **Detect dialogue blocks.** Specify provenance and version metadata.
0435. **Detect dialogue blocks.** Specify normal and failure behavior.
0436. **Detect dialogue blocks.** Specify retry, idempotency, and recovery behavior.
0437. **Detect dialogue blocks.** Specify user-visible status and feedback.
0438. **Detect dialogue blocks.** Specify tests and acceptance evidence.
0439. **Detect dialogue blocks.** Specify privacy and rights constraints.
0440. **Detect dialogue blocks.** Specify documentation and operational support.
0441. **Detect parentheticals.** Specify the responsible module and owner.
0442. **Detect parentheticals.** Specify inputs, outputs, and validation.
0443. **Detect parentheticals.** Specify authorization and data boundaries.
0444. **Detect parentheticals.** Specify provenance and version metadata.
0445. **Detect parentheticals.** Specify normal and failure behavior.
0446. **Detect parentheticals.** Specify retry, idempotency, and recovery behavior.
0447. **Detect parentheticals.** Specify user-visible status and feedback.
0448. **Detect parentheticals.** Specify tests and acceptance evidence.
0449. **Detect parentheticals.** Specify privacy and rights constraints.
0450. **Detect parentheticals.** Specify documentation and operational support.
0451. **Detect transitions.** Specify the responsible module and owner.
0452. **Detect transitions.** Specify inputs, outputs, and validation.
0453. **Detect transitions.** Specify authorization and data boundaries.
0454. **Detect transitions.** Specify provenance and version metadata.
0455. **Detect transitions.** Specify normal and failure behavior.
0456. **Detect transitions.** Specify retry, idempotency, and recovery behavior.
0457. **Detect transitions.** Specify user-visible status and feedback.
0458. **Detect transitions.** Specify tests and acceptance evidence.
0459. **Detect transitions.** Specify privacy and rights constraints.
0460. **Detect transitions.** Specify documentation and operational support.
0461. **Detect voice-over and off-screen extensions.** Specify the responsible module and owner.
0462. **Detect voice-over and off-screen extensions.** Specify inputs, outputs, and validation.
0463. **Detect voice-over and off-screen extensions.** Specify authorization and data boundaries.
0464. **Detect voice-over and off-screen extensions.** Specify provenance and version metadata.
0465. **Detect voice-over and off-screen extensions.** Specify normal and failure behavior.
0466. **Detect voice-over and off-screen extensions.** Specify retry, idempotency, and recovery behavior.
0467. **Detect voice-over and off-screen extensions.** Specify user-visible status and feedback.
0468. **Detect voice-over and off-screen extensions.** Specify tests and acceptance evidence.
0469. **Detect voice-over and off-screen extensions.** Specify privacy and rights constraints.
0470. **Detect voice-over and off-screen extensions.** Specify documentation and operational support.
0471. **Detect montage and intercut structures.** Specify the responsible module and owner.
0472. **Detect montage and intercut structures.** Specify inputs, outputs, and validation.
0473. **Detect montage and intercut structures.** Specify authorization and data boundaries.
0474. **Detect montage and intercut structures.** Specify provenance and version metadata.
0475. **Detect montage and intercut structures.** Specify normal and failure behavior.
0476. **Detect montage and intercut structures.** Specify retry, idempotency, and recovery behavior.
0477. **Detect montage and intercut structures.** Specify user-visible status and feedback.
0478. **Detect montage and intercut structures.** Specify tests and acceptance evidence.
0479. **Detect montage and intercut structures.** Specify privacy and rights constraints.
0480. **Detect montage and intercut structures.** Specify documentation and operational support.
0481. **Detect flashbacks and flash-forwards.** Specify the responsible module and owner.
0482. **Detect flashbacks and flash-forwards.** Specify inputs, outputs, and validation.
0483. **Detect flashbacks and flash-forwards.** Specify authorization and data boundaries.
0484. **Detect flashbacks and flash-forwards.** Specify provenance and version metadata.
0485. **Detect flashbacks and flash-forwards.** Specify normal and failure behavior.
0486. **Detect flashbacks and flash-forwards.** Specify retry, idempotency, and recovery behavior.
0487. **Detect flashbacks and flash-forwards.** Specify user-visible status and feedback.
0488. **Detect flashbacks and flash-forwards.** Specify tests and acceptance evidence.
0489. **Detect flashbacks and flash-forwards.** Specify privacy and rights constraints.
0490. **Detect flashbacks and flash-forwards.** Specify documentation and operational support.
0491. **Preserve unknown elements and classification confidence.** Specify the responsible module and owner.
0492. **Preserve unknown elements and classification confidence.** Specify inputs, outputs, and validation.
0493. **Preserve unknown elements and classification confidence.** Specify authorization and data boundaries.
0494. **Preserve unknown elements and classification confidence.** Specify provenance and version metadata.
0495. **Preserve unknown elements and classification confidence.** Specify normal and failure behavior.
0496. **Preserve unknown elements and classification confidence.** Specify retry, idempotency, and recovery behavior.
0497. **Preserve unknown elements and classification confidence.** Specify user-visible status and feedback.
0498. **Preserve unknown elements and classification confidence.** Specify tests and acceptance evidence.
0499. **Preserve unknown elements and classification confidence.** Specify privacy and rights constraints.
0500. **Preserve unknown elements and classification confidence.** Specify documentation and operational support.

### Metadata and taxonomy

0501. **Store original source labels separately from normalized labels.** Specify the responsible module and owner.
0502. **Store original source labels separately from normalized labels.** Specify inputs, outputs, and validation.
0503. **Store original source labels separately from normalized labels.** Specify authorization and data boundaries.
0504. **Store original source labels separately from normalized labels.** Specify provenance and version metadata.
0505. **Store original source labels separately from normalized labels.** Specify normal and failure behavior.
0506. **Store original source labels separately from normalized labels.** Specify retry, idempotency, and recovery behavior.
0507. **Store original source labels separately from normalized labels.** Specify user-visible status and feedback.
0508. **Store original source labels separately from normalized labels.** Specify tests and acceptance evidence.
0509. **Store original source labels separately from normalized labels.** Specify privacy and rights constraints.
0510. **Store original source labels separately from normalized labels.** Specify documentation and operational support.
0511. **Support multiple genres per screenplay.** Specify the responsible module and owner.
0512. **Support multiple genres per screenplay.** Specify inputs, outputs, and validation.
0513. **Support multiple genres per screenplay.** Specify authorization and data boundaries.
0514. **Support multiple genres per screenplay.** Specify provenance and version metadata.
0515. **Support multiple genres per screenplay.** Specify normal and failure behavior.
0516. **Support multiple genres per screenplay.** Specify retry, idempotency, and recovery behavior.
0517. **Support multiple genres per screenplay.** Specify user-visible status and feedback.
0518. **Support multiple genres per screenplay.** Specify tests and acceptance evidence.
0519. **Support multiple genres per screenplay.** Specify privacy and rights constraints.
0520. **Support multiple genres per screenplay.** Specify documentation and operational support.
0521. **Store language and dialogue languages separately.** Specify the responsible module and owner.
0522. **Store language and dialogue languages separately.** Specify inputs, outputs, and validation.
0523. **Store language and dialogue languages separately.** Specify authorization and data boundaries.
0524. **Store language and dialogue languages separately.** Specify provenance and version metadata.
0525. **Store language and dialogue languages separately.** Specify normal and failure behavior.
0526. **Store language and dialogue languages separately.** Specify retry, idempotency, and recovery behavior.
0527. **Store language and dialogue languages separately.** Specify user-visible status and feedback.
0528. **Store language and dialogue languages separately.** Specify tests and acceptance evidence.
0529. **Store language and dialogue languages separately.** Specify privacy and rights constraints.
0530. **Store language and dialogue languages separately.** Specify documentation and operational support.
0531. **Record country only when supported by evidence.** Specify the responsible module and owner.
0532. **Record country only when supported by evidence.** Specify inputs, outputs, and validation.
0533. **Record country only when supported by evidence.** Specify authorization and data boundaries.
0534. **Record country only when supported by evidence.** Specify provenance and version metadata.
0535. **Record country only when supported by evidence.** Specify normal and failure behavior.
0536. **Record country only when supported by evidence.** Specify retry, idempotency, and recovery behavior.
0537. **Record country only when supported by evidence.** Specify user-visible status and feedback.
0538. **Record country only when supported by evidence.** Specify tests and acceptance evidence.
0539. **Record country only when supported by evidence.** Specify privacy and rights constraints.
0540. **Record country only when supported by evidence.** Specify documentation and operational support.
0541. **Record release year and its provenance.** Specify the responsible module and owner.
0542. **Record release year and its provenance.** Specify inputs, outputs, and validation.
0543. **Record release year and its provenance.** Specify authorization and data boundaries.
0544. **Record release year and its provenance.** Specify provenance and version metadata.
0545. **Record release year and its provenance.** Specify normal and failure behavior.
0546. **Record release year and its provenance.** Specify retry, idempotency, and recovery behavior.
0547. **Record release year and its provenance.** Specify user-visible status and feedback.
0548. **Record release year and its provenance.** Specify tests and acceptance evidence.
0549. **Record release year and its provenance.** Specify privacy and rights constraints.
0550. **Record release year and its provenance.** Specify documentation and operational support.
0551. **Distinguish shooting scripts from transcripts.** Specify the responsible module and owner.
0552. **Distinguish shooting scripts from transcripts.** Specify inputs, outputs, and validation.
0553. **Distinguish shooting scripts from transcripts.** Specify authorization and data boundaries.
0554. **Distinguish shooting scripts from transcripts.** Specify provenance and version metadata.
0555. **Distinguish shooting scripts from transcripts.** Specify normal and failure behavior.
0556. **Distinguish shooting scripts from transcripts.** Specify retry, idempotency, and recovery behavior.
0557. **Distinguish shooting scripts from transcripts.** Specify user-visible status and feedback.
0558. **Distinguish shooting scripts from transcripts.** Specify tests and acceptance evidence.
0559. **Distinguish shooting scripts from transcripts.** Specify privacy and rights constraints.
0560. **Distinguish shooting scripts from transcripts.** Specify documentation and operational support.
0561. **Record completeness and draft status.** Specify the responsible module and owner.
0562. **Record completeness and draft status.** Specify inputs, outputs, and validation.
0563. **Record completeness and draft status.** Specify authorization and data boundaries.
0564. **Record completeness and draft status.** Specify provenance and version metadata.
0565. **Record completeness and draft status.** Specify normal and failure behavior.
0566. **Record completeness and draft status.** Specify retry, idempotency, and recovery behavior.
0567. **Record completeness and draft status.** Specify user-visible status and feedback.
0568. **Record completeness and draft status.** Specify tests and acceptance evidence.
0569. **Record completeness and draft status.** Specify privacy and rights constraints.
0570. **Record completeness and draft status.** Specify documentation and operational support.
0571. **Detect duplicate and near-duplicate documents.** Specify the responsible module and owner.
0572. **Detect duplicate and near-duplicate documents.** Specify inputs, outputs, and validation.
0573. **Detect duplicate and near-duplicate documents.** Specify authorization and data boundaries.
0574. **Detect duplicate and near-duplicate documents.** Specify provenance and version metadata.
0575. **Detect duplicate and near-duplicate documents.** Specify normal and failure behavior.
0576. **Detect duplicate and near-duplicate documents.** Specify retry, idempotency, and recovery behavior.
0577. **Detect duplicate and near-duplicate documents.** Specify user-visible status and feedback.
0578. **Detect duplicate and near-duplicate documents.** Specify tests and acceptance evidence.
0579. **Detect duplicate and near-duplicate documents.** Specify privacy and rights constraints.
0580. **Detect duplicate and near-duplicate documents.** Specify documentation and operational support.
0581. **Keep different screenplay drafts distinct.** Specify the responsible module and owner.
0582. **Keep different screenplay drafts distinct.** Specify inputs, outputs, and validation.
0583. **Keep different screenplay drafts distinct.** Specify authorization and data boundaries.
0584. **Keep different screenplay drafts distinct.** Specify provenance and version metadata.
0585. **Keep different screenplay drafts distinct.** Specify normal and failure behavior.
0586. **Keep different screenplay drafts distinct.** Specify retry, idempotency, and recovery behavior.
0587. **Keep different screenplay drafts distinct.** Specify user-visible status and feedback.
0588. **Keep different screenplay drafts distinct.** Specify tests and acceptance evidence.
0589. **Keep different screenplay drafts distinct.** Specify privacy and rights constraints.
0590. **Keep different screenplay drafts distinct.** Specify documentation and operational support.
0591. **Version taxonomy definitions.** Specify the responsible module and owner.
0592. **Version taxonomy definitions.** Specify inputs, outputs, and validation.
0593. **Version taxonomy definitions.** Specify authorization and data boundaries.
0594. **Version taxonomy definitions.** Specify provenance and version metadata.
0595. **Version taxonomy definitions.** Specify normal and failure behavior.
0596. **Version taxonomy definitions.** Specify retry, idempotency, and recovery behavior.
0597. **Version taxonomy definitions.** Specify user-visible status and feedback.
0598. **Version taxonomy definitions.** Specify tests and acceptance evidence.
0599. **Version taxonomy definitions.** Specify privacy and rights constraints.
0600. **Version taxonomy definitions.** Specify documentation and operational support.

### Machine learning

0601. **Create a baseline before training a specialized model.** Specify the responsible module and owner.
0602. **Create a baseline before training a specialized model.** Specify inputs, outputs, and validation.
0603. **Create a baseline before training a specialized model.** Specify authorization and data boundaries.
0604. **Create a baseline before training a specialized model.** Specify provenance and version metadata.
0605. **Create a baseline before training a specialized model.** Specify normal and failure behavior.
0606. **Create a baseline before training a specialized model.** Specify retry, idempotency, and recovery behavior.
0607. **Create a baseline before training a specialized model.** Specify user-visible status and feedback.
0608. **Create a baseline before training a specialized model.** Specify tests and acceptance evidence.
0609. **Create a baseline before training a specialized model.** Specify privacy and rights constraints.
0610. **Create a baseline before training a specialized model.** Specify documentation and operational support.
0611. **Define a labeled evaluation set.** Specify the responsible module and owner.
0612. **Define a labeled evaluation set.** Specify inputs, outputs, and validation.
0613. **Define a labeled evaluation set.** Specify authorization and data boundaries.
0614. **Define a labeled evaluation set.** Specify provenance and version metadata.
0615. **Define a labeled evaluation set.** Specify normal and failure behavior.
0616. **Define a labeled evaluation set.** Specify retry, idempotency, and recovery behavior.
0617. **Define a labeled evaluation set.** Specify user-visible status and feedback.
0618. **Define a labeled evaluation set.** Specify tests and acceptance evidence.
0619. **Define a labeled evaluation set.** Specify privacy and rights constraints.
0620. **Define a labeled evaluation set.** Specify documentation and operational support.
0621. **Prevent screenplay-level data leakage between splits.** Specify the responsible module and owner.
0622. **Prevent screenplay-level data leakage between splits.** Specify inputs, outputs, and validation.
0623. **Prevent screenplay-level data leakage between splits.** Specify authorization and data boundaries.
0624. **Prevent screenplay-level data leakage between splits.** Specify provenance and version metadata.
0625. **Prevent screenplay-level data leakage between splits.** Specify normal and failure behavior.
0626. **Prevent screenplay-level data leakage between splits.** Specify retry, idempotency, and recovery behavior.
0627. **Prevent screenplay-level data leakage between splits.** Specify user-visible status and feedback.
0628. **Prevent screenplay-level data leakage between splits.** Specify tests and acceptance evidence.
0629. **Prevent screenplay-level data leakage between splits.** Specify privacy and rights constraints.
0630. **Prevent screenplay-level data leakage between splits.** Specify documentation and operational support.
0631. **Measure precision, recall, and F1 for classifiers.** Specify the responsible module and owner.
0632. **Measure precision, recall, and F1 for classifiers.** Specify inputs, outputs, and validation.
0633. **Measure precision, recall, and F1 for classifiers.** Specify authorization and data boundaries.
0634. **Measure precision, recall, and F1 for classifiers.** Specify provenance and version metadata.
0635. **Measure precision, recall, and F1 for classifiers.** Specify normal and failure behavior.
0636. **Measure precision, recall, and F1 for classifiers.** Specify retry, idempotency, and recovery behavior.
0637. **Measure precision, recall, and F1 for classifiers.** Specify user-visible status and feedback.
0638. **Measure precision, recall, and F1 for classifiers.** Specify tests and acceptance evidence.
0639. **Measure precision, recall, and F1 for classifiers.** Specify privacy and rights constraints.
0640. **Measure precision, recall, and F1 for classifiers.** Specify documentation and operational support.
0641. **Evaluate across languages and formatting variations.** Specify the responsible module and owner.
0642. **Evaluate across languages and formatting variations.** Specify inputs, outputs, and validation.
0643. **Evaluate across languages and formatting variations.** Specify authorization and data boundaries.
0644. **Evaluate across languages and formatting variations.** Specify provenance and version metadata.
0645. **Evaluate across languages and formatting variations.** Specify normal and failure behavior.
0646. **Evaluate across languages and formatting variations.** Specify retry, idempotency, and recovery behavior.
0647. **Evaluate across languages and formatting variations.** Specify user-visible status and feedback.
0648. **Evaluate across languages and formatting variations.** Specify tests and acceptance evidence.
0649. **Evaluate across languages and formatting variations.** Specify privacy and rights constraints.
0650. **Evaluate across languages and formatting variations.** Specify documentation and operational support.
0651. **Use clustering for exploration, not universal claims.** Specify the responsible module and owner.
0652. **Use clustering for exploration, not universal claims.** Specify inputs, outputs, and validation.
0653. **Use clustering for exploration, not universal claims.** Specify authorization and data boundaries.
0654. **Use clustering for exploration, not universal claims.** Specify provenance and version metadata.
0655. **Use clustering for exploration, not universal claims.** Specify normal and failure behavior.
0656. **Use clustering for exploration, not universal claims.** Specify retry, idempotency, and recovery behavior.
0657. **Use clustering for exploration, not universal claims.** Specify user-visible status and feedback.
0658. **Use clustering for exploration, not universal claims.** Specify tests and acceptance evidence.
0659. **Use clustering for exploration, not universal claims.** Specify privacy and rights constraints.
0660. **Use clustering for exploration, not universal claims.** Specify documentation and operational support.
0661. **Track training data and model versions.** Specify the responsible module and owner.
0662. **Track training data and model versions.** Specify inputs, outputs, and validation.
0663. **Track training data and model versions.** Specify authorization and data boundaries.
0664. **Track training data and model versions.** Specify provenance and version metadata.
0665. **Track training data and model versions.** Specify normal and failure behavior.
0666. **Track training data and model versions.** Specify retry, idempotency, and recovery behavior.
0667. **Track training data and model versions.** Specify user-visible status and feedback.
0668. **Track training data and model versions.** Specify tests and acceptance evidence.
0669. **Track training data and model versions.** Specify privacy and rights constraints.
0670. **Track training data and model versions.** Specify documentation and operational support.
0671. **Track code, configuration, and random seeds.** Specify the responsible module and owner.
0672. **Track code, configuration, and random seeds.** Specify inputs, outputs, and validation.
0673. **Track code, configuration, and random seeds.** Specify authorization and data boundaries.
0674. **Track code, configuration, and random seeds.** Specify provenance and version metadata.
0675. **Track code, configuration, and random seeds.** Specify normal and failure behavior.
0676. **Track code, configuration, and random seeds.** Specify retry, idempotency, and recovery behavior.
0677. **Track code, configuration, and random seeds.** Specify user-visible status and feedback.
0678. **Track code, configuration, and random seeds.** Specify tests and acceptance evidence.
0679. **Track code, configuration, and random seeds.** Specify privacy and rights constraints.
0680. **Track code, configuration, and random seeds.** Specify documentation and operational support.
0681. **Require evaluation gates before deployment.** Specify the responsible module and owner.
0682. **Require evaluation gates before deployment.** Specify inputs, outputs, and validation.
0683. **Require evaluation gates before deployment.** Specify authorization and data boundaries.
0684. **Require evaluation gates before deployment.** Specify provenance and version metadata.
0685. **Require evaluation gates before deployment.** Specify normal and failure behavior.
0686. **Require evaluation gates before deployment.** Specify retry, idempotency, and recovery behavior.
0687. **Require evaluation gates before deployment.** Specify user-visible status and feedback.
0688. **Require evaluation gates before deployment.** Specify tests and acceptance evidence.
0689. **Require evaluation gates before deployment.** Specify privacy and rights constraints.
0690. **Require evaluation gates before deployment.** Specify documentation and operational support.
0691. **Document limitations and rollback procedure.** Specify the responsible module and owner.
0692. **Document limitations and rollback procedure.** Specify inputs, outputs, and validation.
0693. **Document limitations and rollback procedure.** Specify authorization and data boundaries.
0694. **Document limitations and rollback procedure.** Specify provenance and version metadata.
0695. **Document limitations and rollback procedure.** Specify normal and failure behavior.
0696. **Document limitations and rollback procedure.** Specify retry, idempotency, and recovery behavior.
0697. **Document limitations and rollback procedure.** Specify user-visible status and feedback.
0698. **Document limitations and rollback procedure.** Specify tests and acceptance evidence.
0699. **Document limitations and rollback procedure.** Specify privacy and rights constraints.
0700. **Document limitations and rollback procedure.** Specify documentation and operational support.

### Narrative analytics

0701. **Analyze scene length distributions.** Specify the responsible module and owner.
0702. **Analyze scene length distributions.** Specify inputs, outputs, and validation.
0703. **Analyze scene length distributions.** Specify authorization and data boundaries.
0704. **Analyze scene length distributions.** Specify provenance and version metadata.
0705. **Analyze scene length distributions.** Specify normal and failure behavior.
0706. **Analyze scene length distributions.** Specify retry, idempotency, and recovery behavior.
0707. **Analyze scene length distributions.** Specify user-visible status and feedback.
0708. **Analyze scene length distributions.** Specify tests and acceptance evidence.
0709. **Analyze scene length distributions.** Specify privacy and rights constraints.
0710. **Analyze scene length distributions.** Specify documentation and operational support.
0711. **Analyze action-to-dialogue ratios.** Specify the responsible module and owner.
0712. **Analyze action-to-dialogue ratios.** Specify inputs, outputs, and validation.
0713. **Analyze action-to-dialogue ratios.** Specify authorization and data boundaries.
0714. **Analyze action-to-dialogue ratios.** Specify provenance and version metadata.
0715. **Analyze action-to-dialogue ratios.** Specify normal and failure behavior.
0716. **Analyze action-to-dialogue ratios.** Specify retry, idempotency, and recovery behavior.
0717. **Analyze action-to-dialogue ratios.** Specify user-visible status and feedback.
0718. **Analyze action-to-dialogue ratios.** Specify tests and acceptance evidence.
0719. **Analyze action-to-dialogue ratios.** Specify privacy and rights constraints.
0720. **Analyze action-to-dialogue ratios.** Specify documentation and operational support.
0721. **Analyze dialogue turn patterns.** Specify the responsible module and owner.
0722. **Analyze dialogue turn patterns.** Specify inputs, outputs, and validation.
0723. **Analyze dialogue turn patterns.** Specify authorization and data boundaries.
0724. **Analyze dialogue turn patterns.** Specify provenance and version metadata.
0725. **Analyze dialogue turn patterns.** Specify normal and failure behavior.
0726. **Analyze dialogue turn patterns.** Specify retry, idempotency, and recovery behavior.
0727. **Analyze dialogue turn patterns.** Specify user-visible status and feedback.
0728. **Analyze dialogue turn patterns.** Specify tests and acceptance evidence.
0729. **Analyze dialogue turn patterns.** Specify privacy and rights constraints.
0730. **Analyze dialogue turn patterns.** Specify documentation and operational support.
0731. **Analyze character appearance distributions.** Specify the responsible module and owner.
0732. **Analyze character appearance distributions.** Specify inputs, outputs, and validation.
0733. **Analyze character appearance distributions.** Specify authorization and data boundaries.
0734. **Analyze character appearance distributions.** Specify provenance and version metadata.
0735. **Analyze character appearance distributions.** Specify normal and failure behavior.
0736. **Analyze character appearance distributions.** Specify retry, idempotency, and recovery behavior.
0737. **Analyze character appearance distributions.** Specify user-visible status and feedback.
0738. **Analyze character appearance distributions.** Specify tests and acceptance evidence.
0739. **Analyze character appearance distributions.** Specify privacy and rights constraints.
0740. **Analyze character appearance distributions.** Specify documentation and operational support.
0741. **Analyze scene transitions.** Specify the responsible module and owner.
0742. **Analyze scene transitions.** Specify inputs, outputs, and validation.
0743. **Analyze scene transitions.** Specify authorization and data boundaries.
0744. **Analyze scene transitions.** Specify provenance and version metadata.
0745. **Analyze scene transitions.** Specify normal and failure behavior.
0746. **Analyze scene transitions.** Specify retry, idempotency, and recovery behavior.
0747. **Analyze scene transitions.** Specify user-visible status and feedback.
0748. **Analyze scene transitions.** Specify tests and acceptance evidence.
0749. **Analyze scene transitions.** Specify privacy and rights constraints.
0750. **Analyze scene transitions.** Specify documentation and operational support.
0751. **Analyze opening scene functions.** Specify the responsible module and owner.
0752. **Analyze opening scene functions.** Specify inputs, outputs, and validation.
0753. **Analyze opening scene functions.** Specify authorization and data boundaries.
0754. **Analyze opening scene functions.** Specify provenance and version metadata.
0755. **Analyze opening scene functions.** Specify normal and failure behavior.
0756. **Analyze opening scene functions.** Specify retry, idempotency, and recovery behavior.
0757. **Analyze opening scene functions.** Specify user-visible status and feedback.
0758. **Analyze opening scene functions.** Specify tests and acceptance evidence.
0759. **Analyze opening scene functions.** Specify privacy and rights constraints.
0760. **Analyze opening scene functions.** Specify documentation and operational support.
0761. **Analyze setup and payoff hypotheses.** Specify the responsible module and owner.
0762. **Analyze setup and payoff hypotheses.** Specify inputs, outputs, and validation.
0763. **Analyze setup and payoff hypotheses.** Specify authorization and data boundaries.
0764. **Analyze setup and payoff hypotheses.** Specify provenance and version metadata.
0765. **Analyze setup and payoff hypotheses.** Specify normal and failure behavior.
0766. **Analyze setup and payoff hypotheses.** Specify retry, idempotency, and recovery behavior.
0767. **Analyze setup and payoff hypotheses.** Specify user-visible status and feedback.
0768. **Analyze setup and payoff hypotheses.** Specify tests and acceptance evidence.
0769. **Analyze setup and payoff hypotheses.** Specify privacy and rights constraints.
0770. **Analyze setup and payoff hypotheses.** Specify documentation and operational support.
0771. **Analyze conflict and escalation patterns.** Specify the responsible module and owner.
0772. **Analyze conflict and escalation patterns.** Specify inputs, outputs, and validation.
0773. **Analyze conflict and escalation patterns.** Specify authorization and data boundaries.
0774. **Analyze conflict and escalation patterns.** Specify provenance and version metadata.
0775. **Analyze conflict and escalation patterns.** Specify normal and failure behavior.
0776. **Analyze conflict and escalation patterns.** Specify retry, idempotency, and recovery behavior.
0777. **Analyze conflict and escalation patterns.** Specify user-visible status and feedback.
0778. **Analyze conflict and escalation patterns.** Specify tests and acceptance evidence.
0779. **Analyze conflict and escalation patterns.** Specify privacy and rights constraints.
0780. **Analyze conflict and escalation patterns.** Specify documentation and operational support.
0781. **Analyze narrative order versus chronology.** Specify the responsible module and owner.
0782. **Analyze narrative order versus chronology.** Specify inputs, outputs, and validation.
0783. **Analyze narrative order versus chronology.** Specify authorization and data boundaries.
0784. **Analyze narrative order versus chronology.** Specify provenance and version metadata.
0785. **Analyze narrative order versus chronology.** Specify normal and failure behavior.
0786. **Analyze narrative order versus chronology.** Specify retry, idempotency, and recovery behavior.
0787. **Analyze narrative order versus chronology.** Specify user-visible status and feedback.
0788. **Analyze narrative order versus chronology.** Specify tests and acceptance evidence.
0789. **Analyze narrative order versus chronology.** Specify privacy and rights constraints.
0790. **Analyze narrative order versus chronology.** Specify documentation and operational support.
0791. **Report sample size and uncertainty.** Specify the responsible module and owner.
0792. **Report sample size and uncertainty.** Specify inputs, outputs, and validation.
0793. **Report sample size and uncertainty.** Specify authorization and data boundaries.
0794. **Report sample size and uncertainty.** Specify provenance and version metadata.
0795. **Report sample size and uncertainty.** Specify normal and failure behavior.
0796. **Report sample size and uncertainty.** Specify retry, idempotency, and recovery behavior.
0797. **Report sample size and uncertainty.** Specify user-visible status and feedback.
0798. **Report sample size and uncertainty.** Specify tests and acceptance evidence.
0799. **Report sample size and uncertainty.** Specify privacy and rights constraints.
0800. **Report sample size and uncertainty.** Specify documentation and operational support.

### RAG and retrieval

0801. **Separate public/licensed corpus indexes from private project references.** Specify the responsible module and owner.
0802. **Separate public/licensed corpus indexes from private project references.** Specify inputs, outputs, and validation.
0803. **Separate public/licensed corpus indexes from private project references.** Specify authorization and data boundaries.
0804. **Separate public/licensed corpus indexes from private project references.** Specify provenance and version metadata.
0805. **Separate public/licensed corpus indexes from private project references.** Specify normal and failure behavior.
0806. **Separate public/licensed corpus indexes from private project references.** Specify retry, idempotency, and recovery behavior.
0807. **Separate public/licensed corpus indexes from private project references.** Specify user-visible status and feedback.
0808. **Separate public/licensed corpus indexes from private project references.** Specify tests and acceptance evidence.
0809. **Separate public/licensed corpus indexes from private project references.** Specify privacy and rights constraints.
0810. **Separate public/licensed corpus indexes from private project references.** Specify documentation and operational support.
0811. **Store embedding model and version.** Specify the responsible module and owner.
0812. **Store embedding model and version.** Specify inputs, outputs, and validation.
0813. **Store embedding model and version.** Specify authorization and data boundaries.
0814. **Store embedding model and version.** Specify provenance and version metadata.
0815. **Store embedding model and version.** Specify normal and failure behavior.
0816. **Store embedding model and version.** Specify retry, idempotency, and recovery behavior.
0817. **Store embedding model and version.** Specify user-visible status and feedback.
0818. **Store embedding model and version.** Specify tests and acceptance evidence.
0819. **Store embedding model and version.** Specify privacy and rights constraints.
0820. **Store embedding model and version.** Specify documentation and operational support.
0821. **Store source document and chunk provenance.** Specify the responsible module and owner.
0822. **Store source document and chunk provenance.** Specify inputs, outputs, and validation.
0823. **Store source document and chunk provenance.** Specify authorization and data boundaries.
0824. **Store source document and chunk provenance.** Specify provenance and version metadata.
0825. **Store source document and chunk provenance.** Specify normal and failure behavior.
0826. **Store source document and chunk provenance.** Specify retry, idempotency, and recovery behavior.
0827. **Store source document and chunk provenance.** Specify user-visible status and feedback.
0828. **Store source document and chunk provenance.** Specify tests and acceptance evidence.
0829. **Store source document and chunk provenance.** Specify privacy and rights constraints.
0830. **Store source document and chunk provenance.** Specify documentation and operational support.
0831. **Use scene-level and element-level chunking where appropriate.** Specify the responsible module and owner.
0832. **Use scene-level and element-level chunking where appropriate.** Specify inputs, outputs, and validation.
0833. **Use scene-level and element-level chunking where appropriate.** Specify authorization and data boundaries.
0834. **Use scene-level and element-level chunking where appropriate.** Specify provenance and version metadata.
0835. **Use scene-level and element-level chunking where appropriate.** Specify normal and failure behavior.
0836. **Use scene-level and element-level chunking where appropriate.** Specify retry, idempotency, and recovery behavior.
0837. **Use scene-level and element-level chunking where appropriate.** Specify user-visible status and feedback.
0838. **Use scene-level and element-level chunking where appropriate.** Specify tests and acceptance evidence.
0839. **Use scene-level and element-level chunking where appropriate.** Specify privacy and rights constraints.
0840. **Use scene-level and element-level chunking where appropriate.** Specify documentation and operational support.
0841. **Use metadata filters for genre, language, and convention.** Specify the responsible module and owner.
0842. **Use metadata filters for genre, language, and convention.** Specify inputs, outputs, and validation.
0843. **Use metadata filters for genre, language, and convention.** Specify authorization and data boundaries.
0844. **Use metadata filters for genre, language, and convention.** Specify provenance and version metadata.
0845. **Use metadata filters for genre, language, and convention.** Specify normal and failure behavior.
0846. **Use metadata filters for genre, language, and convention.** Specify retry, idempotency, and recovery behavior.
0847. **Use metadata filters for genre, language, and convention.** Specify user-visible status and feedback.
0848. **Use metadata filters for genre, language, and convention.** Specify tests and acceptance evidence.
0849. **Use metadata filters for genre, language, and convention.** Specify privacy and rights constraints.
0850. **Use metadata filters for genre, language, and convention.** Specify documentation and operational support.
0851. **Combine keyword and semantic retrieval where useful.** Specify the responsible module and owner.
0852. **Combine keyword and semantic retrieval where useful.** Specify inputs, outputs, and validation.
0853. **Combine keyword and semantic retrieval where useful.** Specify authorization and data boundaries.
0854. **Combine keyword and semantic retrieval where useful.** Specify provenance and version metadata.
0855. **Combine keyword and semantic retrieval where useful.** Specify normal and failure behavior.
0856. **Combine keyword and semantic retrieval where useful.** Specify retry, idempotency, and recovery behavior.
0857. **Combine keyword and semantic retrieval where useful.** Specify user-visible status and feedback.
0858. **Combine keyword and semantic retrieval where useful.** Specify tests and acceptance evidence.
0859. **Combine keyword and semantic retrieval where useful.** Specify privacy and rights constraints.
0860. **Combine keyword and semantic retrieval where useful.** Specify documentation and operational support.
0861. **Use reranking only when evaluation shows benefit.** Specify the responsible module and owner.
0862. **Use reranking only when evaluation shows benefit.** Specify inputs, outputs, and validation.
0863. **Use reranking only when evaluation shows benefit.** Specify authorization and data boundaries.
0864. **Use reranking only when evaluation shows benefit.** Specify provenance and version metadata.
0865. **Use reranking only when evaluation shows benefit.** Specify normal and failure behavior.
0866. **Use reranking only when evaluation shows benefit.** Specify retry, idempotency, and recovery behavior.
0867. **Use reranking only when evaluation shows benefit.** Specify user-visible status and feedback.
0868. **Use reranking only when evaluation shows benefit.** Specify tests and acceptance evidence.
0869. **Use reranking only when evaluation shows benefit.** Specify privacy and rights constraints.
0870. **Use reranking only when evaluation shows benefit.** Specify documentation and operational support.
0871. **Deduplicate overlapping chunks.** Specify the responsible module and owner.
0872. **Deduplicate overlapping chunks.** Specify inputs, outputs, and validation.
0873. **Deduplicate overlapping chunks.** Specify authorization and data boundaries.
0874. **Deduplicate overlapping chunks.** Specify provenance and version metadata.
0875. **Deduplicate overlapping chunks.** Specify normal and failure behavior.
0876. **Deduplicate overlapping chunks.** Specify retry, idempotency, and recovery behavior.
0877. **Deduplicate overlapping chunks.** Specify user-visible status and feedback.
0878. **Deduplicate overlapping chunks.** Specify tests and acceptance evidence.
0879. **Deduplicate overlapping chunks.** Specify privacy and rights constraints.
0880. **Deduplicate overlapping chunks.** Specify documentation and operational support.
0881. **Enforce rights-aware retrieval filters.** Specify the responsible module and owner.
0882. **Enforce rights-aware retrieval filters.** Specify inputs, outputs, and validation.
0883. **Enforce rights-aware retrieval filters.** Specify authorization and data boundaries.
0884. **Enforce rights-aware retrieval filters.** Specify provenance and version metadata.
0885. **Enforce rights-aware retrieval filters.** Specify normal and failure behavior.
0886. **Enforce rights-aware retrieval filters.** Specify retry, idempotency, and recovery behavior.
0887. **Enforce rights-aware retrieval filters.** Specify user-visible status and feedback.
0888. **Enforce rights-aware retrieval filters.** Specify tests and acceptance evidence.
0889. **Enforce rights-aware retrieval filters.** Specify privacy and rights constraints.
0890. **Enforce rights-aware retrieval filters.** Specify documentation and operational support.
0891. **Measure retrieval relevance and latency.** Specify the responsible module and owner.
0892. **Measure retrieval relevance and latency.** Specify inputs, outputs, and validation.
0893. **Measure retrieval relevance and latency.** Specify authorization and data boundaries.
0894. **Measure retrieval relevance and latency.** Specify provenance and version metadata.
0895. **Measure retrieval relevance and latency.** Specify normal and failure behavior.
0896. **Measure retrieval relevance and latency.** Specify retry, idempotency, and recovery behavior.
0897. **Measure retrieval relevance and latency.** Specify user-visible status and feedback.
0898. **Measure retrieval relevance and latency.** Specify tests and acceptance evidence.
0899. **Measure retrieval relevance and latency.** Specify privacy and rights constraints.
0900. **Measure retrieval relevance and latency.** Specify documentation and operational support.

### Story understanding

0901. **Extract characters and aliases.** Specify the responsible module and owner.
0902. **Extract characters and aliases.** Specify inputs, outputs, and validation.
0903. **Extract characters and aliases.** Specify authorization and data boundaries.
0904. **Extract characters and aliases.** Specify provenance and version metadata.
0905. **Extract characters and aliases.** Specify normal and failure behavior.
0906. **Extract characters and aliases.** Specify retry, idempotency, and recovery behavior.
0907. **Extract characters and aliases.** Specify user-visible status and feedback.
0908. **Extract characters and aliases.** Specify tests and acceptance evidence.
0909. **Extract characters and aliases.** Specify privacy and rights constraints.
0910. **Extract characters and aliases.** Specify documentation and operational support.
0911. **Extract relationships with evidence.** Specify the responsible module and owner.
0912. **Extract relationships with evidence.** Specify inputs, outputs, and validation.
0913. **Extract relationships with evidence.** Specify authorization and data boundaries.
0914. **Extract relationships with evidence.** Specify provenance and version metadata.
0915. **Extract relationships with evidence.** Specify normal and failure behavior.
0916. **Extract relationships with evidence.** Specify retry, idempotency, and recovery behavior.
0917. **Extract relationships with evidence.** Specify user-visible status and feedback.
0918. **Extract relationships with evidence.** Specify tests and acceptance evidence.
0919. **Extract relationships with evidence.** Specify privacy and rights constraints.
0920. **Extract relationships with evidence.** Specify documentation and operational support.
0921. **Extract locations and time references.** Specify the responsible module and owner.
0922. **Extract locations and time references.** Specify inputs, outputs, and validation.
0923. **Extract locations and time references.** Specify authorization and data boundaries.
0924. **Extract locations and time references.** Specify provenance and version metadata.
0925. **Extract locations and time references.** Specify normal and failure behavior.
0926. **Extract locations and time references.** Specify retry, idempotency, and recovery behavior.
0927. **Extract locations and time references.** Specify user-visible status and feedback.
0928. **Extract locations and time references.** Specify tests and acceptance evidence.
0929. **Extract locations and time references.** Specify privacy and rights constraints.
0930. **Extract locations and time references.** Specify documentation and operational support.
0931. **Extract narrative events and story beats.** Specify the responsible module and owner.
0932. **Extract narrative events and story beats.** Specify inputs, outputs, and validation.
0933. **Extract narrative events and story beats.** Specify authorization and data boundaries.
0934. **Extract narrative events and story beats.** Specify provenance and version metadata.
0935. **Extract narrative events and story beats.** Specify normal and failure behavior.
0936. **Extract narrative events and story beats.** Specify retry, idempotency, and recovery behavior.
0937. **Extract narrative events and story beats.** Specify user-visible status and feedback.
0938. **Extract narrative events and story beats.** Specify tests and acceptance evidence.
0939. **Extract narrative events and story beats.** Specify privacy and rights constraints.
0940. **Extract narrative events and story beats.** Specify documentation and operational support.
0941. **Extract existing dialogue separately from prose.** Specify the responsible module and owner.
0942. **Extract existing dialogue separately from prose.** Specify inputs, outputs, and validation.
0943. **Extract existing dialogue separately from prose.** Specify authorization and data boundaries.
0944. **Extract existing dialogue separately from prose.** Specify provenance and version metadata.
0945. **Extract existing dialogue separately from prose.** Specify normal and failure behavior.
0946. **Extract existing dialogue separately from prose.** Specify retry, idempotency, and recovery behavior.
0947. **Extract existing dialogue separately from prose.** Specify user-visible status and feedback.
0948. **Extract existing dialogue separately from prose.** Specify tests and acceptance evidence.
0949. **Extract existing dialogue separately from prose.** Specify privacy and rights constraints.
0950. **Extract existing dialogue separately from prose.** Specify documentation and operational support.
0951. **Distinguish facts from model inferences.** Specify the responsible module and owner.
0952. **Distinguish facts from model inferences.** Specify inputs, outputs, and validation.
0953. **Distinguish facts from model inferences.** Specify authorization and data boundaries.
0954. **Distinguish facts from model inferences.** Specify provenance and version metadata.
0955. **Distinguish facts from model inferences.** Specify normal and failure behavior.
0956. **Distinguish facts from model inferences.** Specify retry, idempotency, and recovery behavior.
0957. **Distinguish facts from model inferences.** Specify user-visible status and feedback.
0958. **Distinguish facts from model inferences.** Specify tests and acceptance evidence.
0959. **Distinguish facts from model inferences.** Specify privacy and rights constraints.
0960. **Distinguish facts from model inferences.** Specify documentation and operational support.
0961. **Attach source passage references.** Specify the responsible module and owner.
0962. **Attach source passage references.** Specify inputs, outputs, and validation.
0963. **Attach source passage references.** Specify authorization and data boundaries.
0964. **Attach source passage references.** Specify provenance and version metadata.
0965. **Attach source passage references.** Specify normal and failure behavior.
0966. **Attach source passage references.** Specify retry, idempotency, and recovery behavior.
0967. **Attach source passage references.** Specify user-visible status and feedback.
0968. **Attach source passage references.** Specify tests and acceptance evidence.
0969. **Attach source passage references.** Specify privacy and rights constraints.
0970. **Attach source passage references.** Specify documentation and operational support.
0971. **Identify contradictions and uncertainty.** Specify the responsible module and owner.
0972. **Identify contradictions and uncertainty.** Specify inputs, outputs, and validation.
0973. **Identify contradictions and uncertainty.** Specify authorization and data boundaries.
0974. **Identify contradictions and uncertainty.** Specify provenance and version metadata.
0975. **Identify contradictions and uncertainty.** Specify normal and failure behavior.
0976. **Identify contradictions and uncertainty.** Specify retry, idempotency, and recovery behavior.
0977. **Identify contradictions and uncertainty.** Specify user-visible status and feedback.
0978. **Identify contradictions and uncertainty.** Specify tests and acceptance evidence.
0979. **Identify contradictions and uncertainty.** Specify privacy and rights constraints.
0980. **Identify contradictions and uncertainty.** Specify documentation and operational support.
0981. **Allow user corrections.** Specify the responsible module and owner.
0982. **Allow user corrections.** Specify inputs, outputs, and validation.
0983. **Allow user corrections.** Specify authorization and data boundaries.
0984. **Allow user corrections.** Specify provenance and version metadata.
0985. **Allow user corrections.** Specify normal and failure behavior.
0986. **Allow user corrections.** Specify retry, idempotency, and recovery behavior.
0987. **Allow user corrections.** Specify user-visible status and feedback.
0988. **Allow user corrections.** Specify tests and acceptance evidence.
0989. **Allow user corrections.** Specify privacy and rights constraints.
0990. **Allow user corrections.** Specify documentation and operational support.
0991. **Version and approve the Story Bible.** Specify the responsible module and owner.
0992. **Version and approve the Story Bible.** Specify inputs, outputs, and validation.
0993. **Version and approve the Story Bible.** Specify authorization and data boundaries.
0994. **Version and approve the Story Bible.** Specify provenance and version metadata.
0995. **Version and approve the Story Bible.** Specify normal and failure behavior.
0996. **Version and approve the Story Bible.** Specify retry, idempotency, and recovery behavior.
0997. **Version and approve the Story Bible.** Specify user-visible status and feedback.
0998. **Version and approve the Story Bible.** Specify tests and acceptance evidence.
0999. **Version and approve the Story Bible.** Specify privacy and rights constraints.
1000. **Version and approve the Story Bible.** Specify documentation and operational support.

### Scene breakdown

1001. **Map major story beats to proposed scenes.** Specify the responsible module and owner.
1002. **Map major story beats to proposed scenes.** Specify inputs, outputs, and validation.
1003. **Map major story beats to proposed scenes.** Specify authorization and data boundaries.
1004. **Map major story beats to proposed scenes.** Specify provenance and version metadata.
1005. **Map major story beats to proposed scenes.** Specify normal and failure behavior.
1006. **Map major story beats to proposed scenes.** Specify retry, idempotency, and recovery behavior.
1007. **Map major story beats to proposed scenes.** Specify user-visible status and feedback.
1008. **Map major story beats to proposed scenes.** Specify tests and acceptance evidence.
1009. **Map major story beats to proposed scenes.** Specify privacy and rights constraints.
1010. **Map major story beats to proposed scenes.** Specify documentation and operational support.
1011. **Give each scene a stable identifier.** Specify the responsible module and owner.
1012. **Give each scene a stable identifier.** Specify inputs, outputs, and validation.
1013. **Give each scene a stable identifier.** Specify authorization and data boundaries.
1014. **Give each scene a stable identifier.** Specify provenance and version metadata.
1015. **Give each scene a stable identifier.** Specify normal and failure behavior.
1016. **Give each scene a stable identifier.** Specify retry, idempotency, and recovery behavior.
1017. **Give each scene a stable identifier.** Specify user-visible status and feedback.
1018. **Give each scene a stable identifier.** Specify tests and acceptance evidence.
1019. **Give each scene a stable identifier.** Specify privacy and rights constraints.
1020. **Give each scene a stable identifier.** Specify documentation and operational support.
1021. **Store scene purpose and dramatic question.** Specify the responsible module and owner.
1022. **Store scene purpose and dramatic question.** Specify inputs, outputs, and validation.
1023. **Store scene purpose and dramatic question.** Specify authorization and data boundaries.
1024. **Store scene purpose and dramatic question.** Specify provenance and version metadata.
1025. **Store scene purpose and dramatic question.** Specify normal and failure behavior.
1026. **Store scene purpose and dramatic question.** Specify retry, idempotency, and recovery behavior.
1027. **Store scene purpose and dramatic question.** Specify user-visible status and feedback.
1028. **Store scene purpose and dramatic question.** Specify tests and acceptance evidence.
1029. **Store scene purpose and dramatic question.** Specify privacy and rights constraints.
1030. **Store scene purpose and dramatic question.** Specify documentation and operational support.
1031. **Store location, time, and characters.** Specify the responsible module and owner.
1032. **Store location, time, and characters.** Specify inputs, outputs, and validation.
1033. **Store location, time, and characters.** Specify authorization and data boundaries.
1034. **Store location, time, and characters.** Specify provenance and version metadata.
1035. **Store location, time, and characters.** Specify normal and failure behavior.
1036. **Store location, time, and characters.** Specify retry, idempotency, and recovery behavior.
1037. **Store location, time, and characters.** Specify user-visible status and feedback.
1038. **Store location, time, and characters.** Specify tests and acceptance evidence.
1039. **Store location, time, and characters.** Specify privacy and rights constraints.
1040. **Store location, time, and characters.** Specify documentation and operational support.
1041. **Store conflict, obstacle, and outcome.** Specify the responsible module and owner.
1042. **Store conflict, obstacle, and outcome.** Specify inputs, outputs, and validation.
1043. **Store conflict, obstacle, and outcome.** Specify authorization and data boundaries.
1044. **Store conflict, obstacle, and outcome.** Specify provenance and version metadata.
1045. **Store conflict, obstacle, and outcome.** Specify normal and failure behavior.
1046. **Store conflict, obstacle, and outcome.** Specify retry, idempotency, and recovery behavior.
1047. **Store conflict, obstacle, and outcome.** Specify user-visible status and feedback.
1048. **Store conflict, obstacle, and outcome.** Specify tests and acceptance evidence.
1049. **Store conflict, obstacle, and outcome.** Specify privacy and rights constraints.
1050. **Store conflict, obstacle, and outcome.** Specify documentation and operational support.
1051. **Store source story references.** Specify the responsible module and owner.
1052. **Store source story references.** Specify inputs, outputs, and validation.
1053. **Store source story references.** Specify authorization and data boundaries.
1054. **Store source story references.** Specify provenance and version metadata.
1055. **Store source story references.** Specify normal and failure behavior.
1056. **Store source story references.** Specify retry, idempotency, and recovery behavior.
1057. **Store source story references.** Specify user-visible status and feedback.
1058. **Store source story references.** Specify tests and acceptance evidence.
1059. **Store source story references.** Specify privacy and rights constraints.
1060. **Store source story references.** Specify documentation and operational support.
1061. **Store continuity dependencies.** Specify the responsible module and owner.
1062. **Store continuity dependencies.** Specify inputs, outputs, and validation.
1063. **Store continuity dependencies.** Specify authorization and data boundaries.
1064. **Store continuity dependencies.** Specify provenance and version metadata.
1065. **Store continuity dependencies.** Specify normal and failure behavior.
1066. **Store continuity dependencies.** Specify retry, idempotency, and recovery behavior.
1067. **Store continuity dependencies.** Specify user-visible status and feedback.
1068. **Store continuity dependencies.** Specify tests and acceptance evidence.
1069. **Store continuity dependencies.** Specify privacy and rights constraints.
1070. **Store continuity dependencies.** Specify documentation and operational support.
1071. **Allow scene merge and split.** Specify the responsible module and owner.
1072. **Allow scene merge and split.** Specify inputs, outputs, and validation.
1073. **Allow scene merge and split.** Specify authorization and data boundaries.
1074. **Allow scene merge and split.** Specify provenance and version metadata.
1075. **Allow scene merge and split.** Specify normal and failure behavior.
1076. **Allow scene merge and split.** Specify retry, idempotency, and recovery behavior.
1077. **Allow scene merge and split.** Specify user-visible status and feedback.
1078. **Allow scene merge and split.** Specify tests and acceptance evidence.
1079. **Allow scene merge and split.** Specify privacy and rights constraints.
1080. **Allow scene merge and split.** Specify documentation and operational support.
1081. **Allow scene reorder and approval.** Specify the responsible module and owner.
1082. **Allow scene reorder and approval.** Specify inputs, outputs, and validation.
1083. **Allow scene reorder and approval.** Specify authorization and data boundaries.
1084. **Allow scene reorder and approval.** Specify provenance and version metadata.
1085. **Allow scene reorder and approval.** Specify normal and failure behavior.
1086. **Allow scene reorder and approval.** Specify retry, idempotency, and recovery behavior.
1087. **Allow scene reorder and approval.** Specify user-visible status and feedback.
1088. **Allow scene reorder and approval.** Specify tests and acceptance evidence.
1089. **Allow scene reorder and approval.** Specify privacy and rights constraints.
1090. **Allow scene reorder and approval.** Specify documentation and operational support.
1091. **Flag unmapped major story beats.** Specify the responsible module and owner.
1092. **Flag unmapped major story beats.** Specify inputs, outputs, and validation.
1093. **Flag unmapped major story beats.** Specify authorization and data boundaries.
1094. **Flag unmapped major story beats.** Specify provenance and version metadata.
1095. **Flag unmapped major story beats.** Specify normal and failure behavior.
1096. **Flag unmapped major story beats.** Specify retry, idempotency, and recovery behavior.
1097. **Flag unmapped major story beats.** Specify user-visible status and feedback.
1098. **Flag unmapped major story beats.** Specify tests and acceptance evidence.
1099. **Flag unmapped major story beats.** Specify privacy and rights constraints.
1100. **Flag unmapped major story beats.** Specify documentation and operational support.

### Generation

1101. **Generate in bounded scene-level units.** Specify the responsible module and owner.
1102. **Generate in bounded scene-level units.** Specify inputs, outputs, and validation.
1103. **Generate in bounded scene-level units.** Specify authorization and data boundaries.
1104. **Generate in bounded scene-level units.** Specify provenance and version metadata.
1105. **Generate in bounded scene-level units.** Specify normal and failure behavior.
1106. **Generate in bounded scene-level units.** Specify retry, idempotency, and recovery behavior.
1107. **Generate in bounded scene-level units.** Specify user-visible status and feedback.
1108. **Generate in bounded scene-level units.** Specify tests and acceptance evidence.
1109. **Generate in bounded scene-level units.** Specify privacy and rights constraints.
1110. **Generate in bounded scene-level units.** Specify documentation and operational support.
1111. **Use the approved Story Bible version.** Specify the responsible module and owner.
1112. **Use the approved Story Bible version.** Specify inputs, outputs, and validation.
1113. **Use the approved Story Bible version.** Specify authorization and data boundaries.
1114. **Use the approved Story Bible version.** Specify provenance and version metadata.
1115. **Use the approved Story Bible version.** Specify normal and failure behavior.
1116. **Use the approved Story Bible version.** Specify retry, idempotency, and recovery behavior.
1117. **Use the approved Story Bible version.** Specify user-visible status and feedback.
1118. **Use the approved Story Bible version.** Specify tests and acceptance evidence.
1119. **Use the approved Story Bible version.** Specify privacy and rights constraints.
1120. **Use the approved Story Bible version.** Specify documentation and operational support.
1121. **Use the approved scene blueprint.** Specify the responsible module and owner.
1122. **Use the approved scene blueprint.** Specify inputs, outputs, and validation.
1123. **Use the approved scene blueprint.** Specify authorization and data boundaries.
1124. **Use the approved scene blueprint.** Specify provenance and version metadata.
1125. **Use the approved scene blueprint.** Specify normal and failure behavior.
1126. **Use the approved scene blueprint.** Specify retry, idempotency, and recovery behavior.
1127. **Use the approved scene blueprint.** Specify user-visible status and feedback.
1128. **Use the approved scene blueprint.** Specify tests and acceptance evidence.
1129. **Use the approved scene blueprint.** Specify privacy and rights constraints.
1130. **Use the approved scene blueprint.** Specify documentation and operational support.
1131. **Retrieve relevant knowledge for each scene.** Specify the responsible module and owner.
1132. **Retrieve relevant knowledge for each scene.** Specify inputs, outputs, and validation.
1133. **Retrieve relevant knowledge for each scene.** Specify authorization and data boundaries.
1134. **Retrieve relevant knowledge for each scene.** Specify provenance and version metadata.
1135. **Retrieve relevant knowledge for each scene.** Specify normal and failure behavior.
1136. **Retrieve relevant knowledge for each scene.** Specify retry, idempotency, and recovery behavior.
1137. **Retrieve relevant knowledge for each scene.** Specify user-visible status and feedback.
1138. **Retrieve relevant knowledge for each scene.** Specify tests and acceptance evidence.
1139. **Retrieve relevant knowledge for each scene.** Specify privacy and rights constraints.
1140. **Retrieve relevant knowledge for each scene.** Specify documentation and operational support.
1141. **Apply the selected screenplay convention.** Specify the responsible module and owner.
1142. **Apply the selected screenplay convention.** Specify inputs, outputs, and validation.
1143. **Apply the selected screenplay convention.** Specify authorization and data boundaries.
1144. **Apply the selected screenplay convention.** Specify provenance and version metadata.
1145. **Apply the selected screenplay convention.** Specify normal and failure behavior.
1146. **Apply the selected screenplay convention.** Specify retry, idempotency, and recovery behavior.
1147. **Apply the selected screenplay convention.** Specify user-visible status and feedback.
1148. **Apply the selected screenplay convention.** Specify tests and acceptance evidence.
1149. **Apply the selected screenplay convention.** Specify privacy and rights constraints.
1150. **Apply the selected screenplay convention.** Specify documentation and operational support.
1151. **Apply language and transliteration settings.** Specify the responsible module and owner.
1152. **Apply language and transliteration settings.** Specify inputs, outputs, and validation.
1153. **Apply language and transliteration settings.** Specify authorization and data boundaries.
1154. **Apply language and transliteration settings.** Specify provenance and version metadata.
1155. **Apply language and transliteration settings.** Specify normal and failure behavior.
1156. **Apply language and transliteration settings.** Specify retry, idempotency, and recovery behavior.
1157. **Apply language and transliteration settings.** Specify user-visible status and feedback.
1158. **Apply language and transliteration settings.** Specify tests and acceptance evidence.
1159. **Apply language and transliteration settings.** Specify privacy and rights constraints.
1160. **Apply language and transliteration settings.** Specify documentation and operational support.
1161. **Preserve locked original dialogue.** Specify the responsible module and owner.
1162. **Preserve locked original dialogue.** Specify inputs, outputs, and validation.
1163. **Preserve locked original dialogue.** Specify authorization and data boundaries.
1164. **Preserve locked original dialogue.** Specify provenance and version metadata.
1165. **Preserve locked original dialogue.** Specify normal and failure behavior.
1166. **Preserve locked original dialogue.** Specify retry, idempotency, and recovery behavior.
1167. **Preserve locked original dialogue.** Specify user-visible status and feedback.
1168. **Preserve locked original dialogue.** Specify tests and acceptance evidence.
1169. **Preserve locked original dialogue.** Specify privacy and rights constraints.
1170. **Preserve locked original dialogue.** Specify documentation and operational support.
1171. **Do not add major plot events in strict mode.** Specify the responsible module and owner.
1172. **Do not add major plot events in strict mode.** Specify inputs, outputs, and validation.
1173. **Do not add major plot events in strict mode.** Specify authorization and data boundaries.
1174. **Do not add major plot events in strict mode.** Specify provenance and version metadata.
1175. **Do not add major plot events in strict mode.** Specify normal and failure behavior.
1176. **Do not add major plot events in strict mode.** Specify retry, idempotency, and recovery behavior.
1177. **Do not add major plot events in strict mode.** Specify user-visible status and feedback.
1178. **Do not add major plot events in strict mode.** Specify tests and acceptance evidence.
1179. **Do not add major plot events in strict mode.** Specify privacy and rights constraints.
1180. **Do not add major plot events in strict mode.** Specify documentation and operational support.
1181. **Validate structured output before persistence.** Specify the responsible module and owner.
1182. **Validate structured output before persistence.** Specify inputs, outputs, and validation.
1183. **Validate structured output before persistence.** Specify authorization and data boundaries.
1184. **Validate structured output before persistence.** Specify provenance and version metadata.
1185. **Validate structured output before persistence.** Specify normal and failure behavior.
1186. **Validate structured output before persistence.** Specify retry, idempotency, and recovery behavior.
1187. **Validate structured output before persistence.** Specify user-visible status and feedback.
1188. **Validate structured output before persistence.** Specify tests and acceptance evidence.
1189. **Validate structured output before persistence.** Specify privacy and rights constraints.
1190. **Validate structured output before persistence.** Specify documentation and operational support.
1191. **Persist partial progress and support safe retry.** Specify the responsible module and owner.
1192. **Persist partial progress and support safe retry.** Specify inputs, outputs, and validation.
1193. **Persist partial progress and support safe retry.** Specify authorization and data boundaries.
1194. **Persist partial progress and support safe retry.** Specify provenance and version metadata.
1195. **Persist partial progress and support safe retry.** Specify normal and failure behavior.
1196. **Persist partial progress and support safe retry.** Specify retry, idempotency, and recovery behavior.
1197. **Persist partial progress and support safe retry.** Specify user-visible status and feedback.
1198. **Persist partial progress and support safe retry.** Specify tests and acceptance evidence.
1199. **Persist partial progress and support safe retry.** Specify privacy and rights constraints.
1200. **Persist partial progress and support safe retry.** Specify documentation and operational support.

### Dialogue and action

1201. **Write action as filmable visual or audible information.** Specify the responsible module and owner.
1202. **Write action as filmable visual or audible information.** Specify inputs, outputs, and validation.
1203. **Write action as filmable visual or audible information.** Specify authorization and data boundaries.
1204. **Write action as filmable visual or audible information.** Specify provenance and version metadata.
1205. **Write action as filmable visual or audible information.** Specify normal and failure behavior.
1206. **Write action as filmable visual or audible information.** Specify retry, idempotency, and recovery behavior.
1207. **Write action as filmable visual or audible information.** Specify user-visible status and feedback.
1208. **Write action as filmable visual or audible information.** Specify tests and acceptance evidence.
1209. **Write action as filmable visual or audible information.** Specify privacy and rights constraints.
1210. **Write action as filmable visual or audible information.** Specify documentation and operational support.
1211. **Do not convert every internal thought into voice-over.** Specify the responsible module and owner.
1212. **Do not convert every internal thought into voice-over.** Specify inputs, outputs, and validation.
1213. **Do not convert every internal thought into voice-over.** Specify authorization and data boundaries.
1214. **Do not convert every internal thought into voice-over.** Specify provenance and version metadata.
1215. **Do not convert every internal thought into voice-over.** Specify normal and failure behavior.
1216. **Do not convert every internal thought into voice-over.** Specify retry, idempotency, and recovery behavior.
1217. **Do not convert every internal thought into voice-over.** Specify user-visible status and feedback.
1218. **Do not convert every internal thought into voice-over.** Specify tests and acceptance evidence.
1219. **Do not convert every internal thought into voice-over.** Specify privacy and rights constraints.
1220. **Do not convert every internal thought into voice-over.** Specify documentation and operational support.
1221. **Preserve the intent of existing dialogue.** Specify the responsible module and owner.
1222. **Preserve the intent of existing dialogue.** Specify inputs, outputs, and validation.
1223. **Preserve the intent of existing dialogue.** Specify authorization and data boundaries.
1224. **Preserve the intent of existing dialogue.** Specify provenance and version metadata.
1225. **Preserve the intent of existing dialogue.** Specify normal and failure behavior.
1226. **Preserve the intent of existing dialogue.** Specify retry, idempotency, and recovery behavior.
1227. **Preserve the intent of existing dialogue.** Specify user-visible status and feedback.
1228. **Preserve the intent of existing dialogue.** Specify tests and acceptance evidence.
1229. **Preserve the intent of existing dialogue.** Specify privacy and rights constraints.
1230. **Preserve the intent of existing dialogue.** Specify documentation and operational support.
1231. **Keep dialogue attribution explicit.** Specify the responsible module and owner.
1232. **Keep dialogue attribution explicit.** Specify inputs, outputs, and validation.
1233. **Keep dialogue attribution explicit.** Specify authorization and data boundaries.
1234. **Keep dialogue attribution explicit.** Specify provenance and version metadata.
1235. **Keep dialogue attribution explicit.** Specify normal and failure behavior.
1236. **Keep dialogue attribution explicit.** Specify retry, idempotency, and recovery behavior.
1237. **Keep dialogue attribution explicit.** Specify user-visible status and feedback.
1238. **Keep dialogue attribution explicit.** Specify tests and acceptance evidence.
1239. **Keep dialogue attribution explicit.** Specify privacy and rights constraints.
1240. **Keep dialogue attribution explicit.** Specify documentation and operational support.
1241. **Maintain character knowledge constraints.** Specify the responsible module and owner.
1242. **Maintain character knowledge constraints.** Specify inputs, outputs, and validation.
1243. **Maintain character knowledge constraints.** Specify authorization and data boundaries.
1244. **Maintain character knowledge constraints.** Specify provenance and version metadata.
1245. **Maintain character knowledge constraints.** Specify normal and failure behavior.
1246. **Maintain character knowledge constraints.** Specify retry, idempotency, and recovery behavior.
1247. **Maintain character knowledge constraints.** Specify user-visible status and feedback.
1248. **Maintain character knowledge constraints.** Specify tests and acceptance evidence.
1249. **Maintain character knowledge constraints.** Specify privacy and rights constraints.
1250. **Maintain character knowledge constraints.** Specify documentation and operational support.
1251. **Support Telugu, Hindi, English, and mixed-language text.** Specify the responsible module and owner.
1252. **Support Telugu, Hindi, English, and mixed-language text.** Specify inputs, outputs, and validation.
1253. **Support Telugu, Hindi, English, and mixed-language text.** Specify authorization and data boundaries.
1254. **Support Telugu, Hindi, English, and mixed-language text.** Specify provenance and version metadata.
1255. **Support Telugu, Hindi, English, and mixed-language text.** Specify normal and failure behavior.
1256. **Support Telugu, Hindi, English, and mixed-language text.** Specify retry, idempotency, and recovery behavior.
1257. **Support Telugu, Hindi, English, and mixed-language text.** Specify user-visible status and feedback.
1258. **Support Telugu, Hindi, English, and mixed-language text.** Specify tests and acceptance evidence.
1259. **Support Telugu, Hindi, English, and mixed-language text.** Specify privacy and rights constraints.
1260. **Support Telugu, Hindi, English, and mixed-language text.** Specify documentation and operational support.
1261. **Preserve names and culturally specific terms.** Specify the responsible module and owner.
1262. **Preserve names and culturally specific terms.** Specify inputs, outputs, and validation.
1263. **Preserve names and culturally specific terms.** Specify authorization and data boundaries.
1264. **Preserve names and culturally specific terms.** Specify provenance and version metadata.
1265. **Preserve names and culturally specific terms.** Specify normal and failure behavior.
1266. **Preserve names and culturally specific terms.** Specify retry, idempotency, and recovery behavior.
1267. **Preserve names and culturally specific terms.** Specify user-visible status and feedback.
1268. **Preserve names and culturally specific terms.** Specify tests and acceptance evidence.
1269. **Preserve names and culturally specific terms.** Specify privacy and rights constraints.
1270. **Preserve names and culturally specific terms.** Specify documentation and operational support.
1271. **Support a project glossary.** Specify the responsible module and owner.
1272. **Support a project glossary.** Specify inputs, outputs, and validation.
1273. **Support a project glossary.** Specify authorization and data boundaries.
1274. **Support a project glossary.** Specify provenance and version metadata.
1275. **Support a project glossary.** Specify normal and failure behavior.
1276. **Support a project glossary.** Specify retry, idempotency, and recovery behavior.
1277. **Support a project glossary.** Specify user-visible status and feedback.
1278. **Support a project glossary.** Specify tests and acceptance evidence.
1279. **Support a project glossary.** Specify privacy and rights constraints.
1280. **Support a project glossary.** Specify documentation and operational support.
1281. **Keep translation separate from generation.** Specify the responsible module and owner.
1282. **Keep translation separate from generation.** Specify inputs, outputs, and validation.
1283. **Keep translation separate from generation.** Specify authorization and data boundaries.
1284. **Keep translation separate from generation.** Specify provenance and version metadata.
1285. **Keep translation separate from generation.** Specify normal and failure behavior.
1286. **Keep translation separate from generation.** Specify retry, idempotency, and recovery behavior.
1287. **Keep translation separate from generation.** Specify user-visible status and feedback.
1288. **Keep translation separate from generation.** Specify tests and acceptance evidence.
1289. **Keep translation separate from generation.** Specify privacy and rights constraints.
1290. **Keep translation separate from generation.** Specify documentation and operational support.
1291. **Avoid unrequested camera directions.** Specify the responsible module and owner.
1292. **Avoid unrequested camera directions.** Specify inputs, outputs, and validation.
1293. **Avoid unrequested camera directions.** Specify authorization and data boundaries.
1294. **Avoid unrequested camera directions.** Specify provenance and version metadata.
1295. **Avoid unrequested camera directions.** Specify normal and failure behavior.
1296. **Avoid unrequested camera directions.** Specify retry, idempotency, and recovery behavior.
1297. **Avoid unrequested camera directions.** Specify user-visible status and feedback.
1298. **Avoid unrequested camera directions.** Specify tests and acceptance evidence.
1299. **Avoid unrequested camera directions.** Specify privacy and rights constraints.
1300. **Avoid unrequested camera directions.** Specify documentation and operational support.

### Continuity

1301. **Check character identity and aliases.** Specify the responsible module and owner.
1302. **Check character identity and aliases.** Specify inputs, outputs, and validation.
1303. **Check character identity and aliases.** Specify authorization and data boundaries.
1304. **Check character identity and aliases.** Specify provenance and version metadata.
1305. **Check character identity and aliases.** Specify normal and failure behavior.
1306. **Check character identity and aliases.** Specify retry, idempotency, and recovery behavior.
1307. **Check character identity and aliases.** Specify user-visible status and feedback.
1308. **Check character identity and aliases.** Specify tests and acceptance evidence.
1309. **Check character identity and aliases.** Specify privacy and rights constraints.
1310. **Check character identity and aliases.** Specify documentation and operational support.
1311. **Check character presence and knowledge.** Specify the responsible module and owner.
1312. **Check character presence and knowledge.** Specify inputs, outputs, and validation.
1313. **Check character presence and knowledge.** Specify authorization and data boundaries.
1314. **Check character presence and knowledge.** Specify provenance and version metadata.
1315. **Check character presence and knowledge.** Specify normal and failure behavior.
1316. **Check character presence and knowledge.** Specify retry, idempotency, and recovery behavior.
1317. **Check character presence and knowledge.** Specify user-visible status and feedback.
1318. **Check character presence and knowledge.** Specify tests and acceptance evidence.
1319. **Check character presence and knowledge.** Specify privacy and rights constraints.
1320. **Check character presence and knowledge.** Specify documentation and operational support.
1321. **Check timeline and time jumps.** Specify the responsible module and owner.
1322. **Check timeline and time jumps.** Specify inputs, outputs, and validation.
1323. **Check timeline and time jumps.** Specify authorization and data boundaries.
1324. **Check timeline and time jumps.** Specify provenance and version metadata.
1325. **Check timeline and time jumps.** Specify normal and failure behavior.
1326. **Check timeline and time jumps.** Specify retry, idempotency, and recovery behavior.
1327. **Check timeline and time jumps.** Specify user-visible status and feedback.
1328. **Check timeline and time jumps.** Specify tests and acceptance evidence.
1329. **Check timeline and time jumps.** Specify privacy and rights constraints.
1330. **Check timeline and time jumps.** Specify documentation and operational support.
1331. **Check location continuity.** Specify the responsible module and owner.
1332. **Check location continuity.** Specify inputs, outputs, and validation.
1333. **Check location continuity.** Specify authorization and data boundaries.
1334. **Check location continuity.** Specify provenance and version metadata.
1335. **Check location continuity.** Specify normal and failure behavior.
1336. **Check location continuity.** Specify retry, idempotency, and recovery behavior.
1337. **Check location continuity.** Specify user-visible status and feedback.
1338. **Check location continuity.** Specify tests and acceptance evidence.
1339. **Check location continuity.** Specify privacy and rights constraints.
1340. **Check location continuity.** Specify documentation and operational support.
1341. **Check important object states.** Specify the responsible module and owner.
1342. **Check important object states.** Specify inputs, outputs, and validation.
1343. **Check important object states.** Specify authorization and data boundaries.
1344. **Check important object states.** Specify provenance and version metadata.
1345. **Check important object states.** Specify normal and failure behavior.
1346. **Check important object states.** Specify retry, idempotency, and recovery behavior.
1347. **Check important object states.** Specify user-visible status and feedback.
1348. **Check important object states.** Specify tests and acceptance evidence.
1349. **Check important object states.** Specify privacy and rights constraints.
1350. **Check important object states.** Specify documentation and operational support.
1351. **Check story beat coverage.** Specify the responsible module and owner.
1352. **Check story beat coverage.** Specify inputs, outputs, and validation.
1353. **Check story beat coverage.** Specify authorization and data boundaries.
1354. **Check story beat coverage.** Specify provenance and version metadata.
1355. **Check story beat coverage.** Specify normal and failure behavior.
1356. **Check story beat coverage.** Specify retry, idempotency, and recovery behavior.
1357. **Check story beat coverage.** Specify user-visible status and feedback.
1358. **Check story beat coverage.** Specify tests and acceptance evidence.
1359. **Check story beat coverage.** Specify privacy and rights constraints.
1360. **Check story beat coverage.** Specify documentation and operational support.
1361. **Check setup and payoff hypotheses.** Specify the responsible module and owner.
1362. **Check setup and payoff hypotheses.** Specify inputs, outputs, and validation.
1363. **Check setup and payoff hypotheses.** Specify authorization and data boundaries.
1364. **Check setup and payoff hypotheses.** Specify provenance and version metadata.
1365. **Check setup and payoff hypotheses.** Specify normal and failure behavior.
1366. **Check setup and payoff hypotheses.** Specify retry, idempotency, and recovery behavior.
1367. **Check setup and payoff hypotheses.** Specify user-visible status and feedback.
1368. **Check setup and payoff hypotheses.** Specify tests and acceptance evidence.
1369. **Check setup and payoff hypotheses.** Specify privacy and rights constraints.
1370. **Check setup and payoff hypotheses.** Specify documentation and operational support.
1371. **Show evidence and affected scenes.** Specify the responsible module and owner.
1372. **Show evidence and affected scenes.** Specify inputs, outputs, and validation.
1373. **Show evidence and affected scenes.** Specify authorization and data boundaries.
1374. **Show evidence and affected scenes.** Specify provenance and version metadata.
1375. **Show evidence and affected scenes.** Specify normal and failure behavior.
1376. **Show evidence and affected scenes.** Specify retry, idempotency, and recovery behavior.
1377. **Show evidence and affected scenes.** Specify user-visible status and feedback.
1378. **Show evidence and affected scenes.** Specify tests and acceptance evidence.
1379. **Show evidence and affected scenes.** Specify privacy and rights constraints.
1380. **Show evidence and affected scenes.** Specify documentation and operational support.
1381. **Allow intentional issues to be dismissed.** Specify the responsible module and owner.
1382. **Allow intentional issues to be dismissed.** Specify inputs, outputs, and validation.
1383. **Allow intentional issues to be dismissed.** Specify authorization and data boundaries.
1384. **Allow intentional issues to be dismissed.** Specify provenance and version metadata.
1385. **Allow intentional issues to be dismissed.** Specify normal and failure behavior.
1386. **Allow intentional issues to be dismissed.** Specify retry, idempotency, and recovery behavior.
1387. **Allow intentional issues to be dismissed.** Specify user-visible status and feedback.
1388. **Allow intentional issues to be dismissed.** Specify tests and acceptance evidence.
1389. **Allow intentional issues to be dismissed.** Specify privacy and rights constraints.
1390. **Allow intentional issues to be dismissed.** Specify documentation and operational support.
1391. **Never modify locked scenes automatically.** Specify the responsible module and owner.
1392. **Never modify locked scenes automatically.** Specify inputs, outputs, and validation.
1393. **Never modify locked scenes automatically.** Specify authorization and data boundaries.
1394. **Never modify locked scenes automatically.** Specify provenance and version metadata.
1395. **Never modify locked scenes automatically.** Specify normal and failure behavior.
1396. **Never modify locked scenes automatically.** Specify retry, idempotency, and recovery behavior.
1397. **Never modify locked scenes automatically.** Specify user-visible status and feedback.
1398. **Never modify locked scenes automatically.** Specify tests and acceptance evidence.
1399. **Never modify locked scenes automatically.** Specify privacy and rights constraints.
1400. **Never modify locked scenes automatically.** Specify documentation and operational support.

### Screenplay editor

1401. **Edit structured screenplay elements.** Specify the responsible module and owner.
1402. **Edit structured screenplay elements.** Specify inputs, outputs, and validation.
1403. **Edit structured screenplay elements.** Specify authorization and data boundaries.
1404. **Edit structured screenplay elements.** Specify provenance and version metadata.
1405. **Edit structured screenplay elements.** Specify normal and failure behavior.
1406. **Edit structured screenplay elements.** Specify retry, idempotency, and recovery behavior.
1407. **Edit structured screenplay elements.** Specify user-visible status and feedback.
1408. **Edit structured screenplay elements.** Specify tests and acceptance evidence.
1409. **Edit structured screenplay elements.** Specify privacy and rights constraints.
1410. **Edit structured screenplay elements.** Specify documentation and operational support.
1411. **Insert and delete elements.** Specify the responsible module and owner.
1412. **Insert and delete elements.** Specify inputs, outputs, and validation.
1413. **Insert and delete elements.** Specify authorization and data boundaries.
1414. **Insert and delete elements.** Specify provenance and version metadata.
1415. **Insert and delete elements.** Specify normal and failure behavior.
1416. **Insert and delete elements.** Specify retry, idempotency, and recovery behavior.
1417. **Insert and delete elements.** Specify user-visible status and feedback.
1418. **Insert and delete elements.** Specify tests and acceptance evidence.
1419. **Insert and delete elements.** Specify privacy and rights constraints.
1420. **Insert and delete elements.** Specify documentation and operational support.
1421. **Move and reorder scenes.** Specify the responsible module and owner.
1422. **Move and reorder scenes.** Specify inputs, outputs, and validation.
1423. **Move and reorder scenes.** Specify authorization and data boundaries.
1424. **Move and reorder scenes.** Specify provenance and version metadata.
1425. **Move and reorder scenes.** Specify normal and failure behavior.
1426. **Move and reorder scenes.** Specify retry, idempotency, and recovery behavior.
1427. **Move and reorder scenes.** Specify user-visible status and feedback.
1428. **Move and reorder scenes.** Specify tests and acceptance evidence.
1429. **Move and reorder scenes.** Specify privacy and rights constraints.
1430. **Move and reorder scenes.** Specify documentation and operational support.
1431. **Lock scenes against automated modification.** Specify the responsible module and owner.
1432. **Lock scenes against automated modification.** Specify inputs, outputs, and validation.
1433. **Lock scenes against automated modification.** Specify authorization and data boundaries.
1434. **Lock scenes against automated modification.** Specify provenance and version metadata.
1435. **Lock scenes against automated modification.** Specify normal and failure behavior.
1436. **Lock scenes against automated modification.** Specify retry, idempotency, and recovery behavior.
1437. **Lock scenes against automated modification.** Specify user-visible status and feedback.
1438. **Lock scenes against automated modification.** Specify tests and acceptance evidence.
1439. **Lock scenes against automated modification.** Specify privacy and rights constraints.
1440. **Lock scenes against automated modification.** Specify documentation and operational support.
1441. **Regenerate one selected scene.** Specify the responsible module and owner.
1442. **Regenerate one selected scene.** Specify inputs, outputs, and validation.
1443. **Regenerate one selected scene.** Specify authorization and data boundaries.
1444. **Regenerate one selected scene.** Specify provenance and version metadata.
1445. **Regenerate one selected scene.** Specify normal and failure behavior.
1446. **Regenerate one selected scene.** Specify retry, idempotency, and recovery behavior.
1447. **Regenerate one selected scene.** Specify user-visible status and feedback.
1448. **Regenerate one selected scene.** Specify tests and acceptance evidence.
1449. **Regenerate one selected scene.** Specify privacy and rights constraints.
1450. **Regenerate one selected scene.** Specify documentation and operational support.
1451. **Regenerate one selected element.** Specify the responsible module and owner.
1452. **Regenerate one selected element.** Specify inputs, outputs, and validation.
1453. **Regenerate one selected element.** Specify authorization and data boundaries.
1454. **Regenerate one selected element.** Specify provenance and version metadata.
1455. **Regenerate one selected element.** Specify normal and failure behavior.
1456. **Regenerate one selected element.** Specify retry, idempotency, and recovery behavior.
1457. **Regenerate one selected element.** Specify user-visible status and feedback.
1458. **Regenerate one selected element.** Specify tests and acceptance evidence.
1459. **Regenerate one selected element.** Specify privacy and rights constraints.
1460. **Regenerate one selected element.** Specify documentation and operational support.
1461. **Autosave with visible status.** Specify the responsible module and owner.
1462. **Autosave with visible status.** Specify inputs, outputs, and validation.
1463. **Autosave with visible status.** Specify authorization and data boundaries.
1464. **Autosave with visible status.** Specify provenance and version metadata.
1465. **Autosave with visible status.** Specify normal and failure behavior.
1466. **Autosave with visible status.** Specify retry, idempotency, and recovery behavior.
1467. **Autosave with visible status.** Specify user-visible status and feedback.
1468. **Autosave with visible status.** Specify tests and acceptance evidence.
1469. **Autosave with visible status.** Specify privacy and rights constraints.
1470. **Autosave with visible status.** Specify documentation and operational support.
1471. **Detect concurrent edit conflicts.** Specify the responsible module and owner.
1472. **Detect concurrent edit conflicts.** Specify inputs, outputs, and validation.
1473. **Detect concurrent edit conflicts.** Specify authorization and data boundaries.
1474. **Detect concurrent edit conflicts.** Specify provenance and version metadata.
1475. **Detect concurrent edit conflicts.** Specify normal and failure behavior.
1476. **Detect concurrent edit conflicts.** Specify retry, idempotency, and recovery behavior.
1477. **Detect concurrent edit conflicts.** Specify user-visible status and feedback.
1478. **Detect concurrent edit conflicts.** Specify tests and acceptance evidence.
1479. **Detect concurrent edit conflicts.** Specify privacy and rights constraints.
1480. **Detect concurrent edit conflicts.** Specify documentation and operational support.
1481. **Provide undo and redo where supported.** Specify the responsible module and owner.
1482. **Provide undo and redo where supported.** Specify inputs, outputs, and validation.
1483. **Provide undo and redo where supported.** Specify authorization and data boundaries.
1484. **Provide undo and redo where supported.** Specify provenance and version metadata.
1485. **Provide undo and redo where supported.** Specify normal and failure behavior.
1486. **Provide undo and redo where supported.** Specify retry, idempotency, and recovery behavior.
1487. **Provide undo and redo where supported.** Specify user-visible status and feedback.
1488. **Provide undo and redo where supported.** Specify tests and acceptance evidence.
1489. **Provide undo and redo where supported.** Specify privacy and rights constraints.
1490. **Provide undo and redo where supported.** Specify documentation and operational support.
1491. **Preserve version history.** Specify the responsible module and owner.
1492. **Preserve version history.** Specify inputs, outputs, and validation.
1493. **Preserve version history.** Specify authorization and data boundaries.
1494. **Preserve version history.** Specify provenance and version metadata.
1495. **Preserve version history.** Specify normal and failure behavior.
1496. **Preserve version history.** Specify retry, idempotency, and recovery behavior.
1497. **Preserve version history.** Specify user-visible status and feedback.
1498. **Preserve version history.** Specify tests and acceptance evidence.
1499. **Preserve version history.** Specify privacy and rights constraints.
1500. **Preserve version history.** Specify documentation and operational support.

### Document rendering

1501. **Separate screenplay semantics from document rendering.** Specify the responsible module and owner.
1502. **Separate screenplay semantics from document rendering.** Specify inputs, outputs, and validation.
1503. **Separate screenplay semantics from document rendering.** Specify authorization and data boundaries.
1504. **Separate screenplay semantics from document rendering.** Specify provenance and version metadata.
1505. **Separate screenplay semantics from document rendering.** Specify normal and failure behavior.
1506. **Separate screenplay semantics from document rendering.** Specify retry, idempotency, and recovery behavior.
1507. **Separate screenplay semantics from document rendering.** Specify user-visible status and feedback.
1508. **Separate screenplay semantics from document rendering.** Specify tests and acceptance evidence.
1509. **Separate screenplay semantics from document rendering.** Specify privacy and rights constraints.
1510. **Separate screenplay semantics from document rendering.** Specify documentation and operational support.
1511. **Define configurable Hollywood formatting.** Specify the responsible module and owner.
1512. **Define configurable Hollywood formatting.** Specify inputs, outputs, and validation.
1513. **Define configurable Hollywood formatting.** Specify authorization and data boundaries.
1514. **Define configurable Hollywood formatting.** Specify provenance and version metadata.
1515. **Define configurable Hollywood formatting.** Specify normal and failure behavior.
1516. **Define configurable Hollywood formatting.** Specify retry, idempotency, and recovery behavior.
1517. **Define configurable Hollywood formatting.** Specify user-visible status and feedback.
1518. **Define configurable Hollywood formatting.** Specify tests and acceptance evidence.
1519. **Define configurable Hollywood formatting.** Specify privacy and rights constraints.
1520. **Define configurable Hollywood formatting.** Specify documentation and operational support.
1521. **Define configurable Indian formatting.** Specify the responsible module and owner.
1522. **Define configurable Indian formatting.** Specify inputs, outputs, and validation.
1523. **Define configurable Indian formatting.** Specify authorization and data boundaries.
1524. **Define configurable Indian formatting.** Specify provenance and version metadata.
1525. **Define configurable Indian formatting.** Specify normal and failure behavior.
1526. **Define configurable Indian formatting.** Specify retry, idempotency, and recovery behavior.
1527. **Define configurable Indian formatting.** Specify user-visible status and feedback.
1528. **Define configurable Indian formatting.** Specify tests and acceptance evidence.
1529. **Define configurable Indian formatting.** Specify privacy and rights constraints.
1530. **Define configurable Indian formatting.** Specify documentation and operational support.
1531. **Support US Letter and A4 profiles.** Specify the responsible module and owner.
1532. **Support US Letter and A4 profiles.** Specify inputs, outputs, and validation.
1533. **Support US Letter and A4 profiles.** Specify authorization and data boundaries.
1534. **Support US Letter and A4 profiles.** Specify provenance and version metadata.
1535. **Support US Letter and A4 profiles.** Specify normal and failure behavior.
1536. **Support US Letter and A4 profiles.** Specify retry, idempotency, and recovery behavior.
1537. **Support US Letter and A4 profiles.** Specify user-visible status and feedback.
1538. **Support US Letter and A4 profiles.** Specify tests and acceptance evidence.
1539. **Support US Letter and A4 profiles.** Specify privacy and rights constraints.
1540. **Support US Letter and A4 profiles.** Specify documentation and operational support.
1541. **Format scene headings deterministically.** Specify the responsible module and owner.
1542. **Format scene headings deterministically.** Specify inputs, outputs, and validation.
1543. **Format scene headings deterministically.** Specify authorization and data boundaries.
1544. **Format scene headings deterministically.** Specify provenance and version metadata.
1545. **Format scene headings deterministically.** Specify normal and failure behavior.
1546. **Format scene headings deterministically.** Specify retry, idempotency, and recovery behavior.
1547. **Format scene headings deterministically.** Specify user-visible status and feedback.
1548. **Format scene headings deterministically.** Specify tests and acceptance evidence.
1549. **Format scene headings deterministically.** Specify privacy and rights constraints.
1550. **Format scene headings deterministically.** Specify documentation and operational support.
1551. **Format action and dialogue blocks.** Specify the responsible module and owner.
1552. **Format action and dialogue blocks.** Specify inputs, outputs, and validation.
1553. **Format action and dialogue blocks.** Specify authorization and data boundaries.
1554. **Format action and dialogue blocks.** Specify provenance and version metadata.
1555. **Format action and dialogue blocks.** Specify normal and failure behavior.
1556. **Format action and dialogue blocks.** Specify retry, idempotency, and recovery behavior.
1557. **Format action and dialogue blocks.** Specify user-visible status and feedback.
1558. **Format action and dialogue blocks.** Specify tests and acceptance evidence.
1559. **Format action and dialogue blocks.** Specify privacy and rights constraints.
1560. **Format action and dialogue blocks.** Specify documentation and operational support.
1561. **Format character cues and parentheticals.** Specify the responsible module and owner.
1562. **Format character cues and parentheticals.** Specify inputs, outputs, and validation.
1563. **Format character cues and parentheticals.** Specify authorization and data boundaries.
1564. **Format character cues and parentheticals.** Specify provenance and version metadata.
1565. **Format character cues and parentheticals.** Specify normal and failure behavior.
1566. **Format character cues and parentheticals.** Specify retry, idempotency, and recovery behavior.
1567. **Format character cues and parentheticals.** Specify user-visible status and feedback.
1568. **Format character cues and parentheticals.** Specify tests and acceptance evidence.
1569. **Format character cues and parentheticals.** Specify privacy and rights constraints.
1570. **Format character cues and parentheticals.** Specify documentation and operational support.
1571. **Handle page breaks and continuation rules.** Specify the responsible module and owner.
1572. **Handle page breaks and continuation rules.** Specify inputs, outputs, and validation.
1573. **Handle page breaks and continuation rules.** Specify authorization and data boundaries.
1574. **Handle page breaks and continuation rules.** Specify provenance and version metadata.
1575. **Handle page breaks and continuation rules.** Specify normal and failure behavior.
1576. **Handle page breaks and continuation rules.** Specify retry, idempotency, and recovery behavior.
1577. **Handle page breaks and continuation rules.** Specify user-visible status and feedback.
1578. **Handle page breaks and continuation rules.** Specify tests and acceptance evidence.
1579. **Handle page breaks and continuation rules.** Specify privacy and rights constraints.
1580. **Handle page breaks and continuation rules.** Specify documentation and operational support.
1581. **Validate Unicode font coverage.** Specify the responsible module and owner.
1582. **Validate Unicode font coverage.** Specify inputs, outputs, and validation.
1583. **Validate Unicode font coverage.** Specify authorization and data boundaries.
1584. **Validate Unicode font coverage.** Specify provenance and version metadata.
1585. **Validate Unicode font coverage.** Specify normal and failure behavior.
1586. **Validate Unicode font coverage.** Specify retry, idempotency, and recovery behavior.
1587. **Validate Unicode font coverage.** Specify user-visible status and feedback.
1588. **Validate Unicode font coverage.** Specify tests and acceptance evidence.
1589. **Validate Unicode font coverage.** Specify privacy and rights constraints.
1590. **Validate Unicode font coverage.** Specify documentation and operational support.
1591. **Reopen and inspect exports before reporting success.** Specify the responsible module and owner.
1592. **Reopen and inspect exports before reporting success.** Specify inputs, outputs, and validation.
1593. **Reopen and inspect exports before reporting success.** Specify authorization and data boundaries.
1594. **Reopen and inspect exports before reporting success.** Specify provenance and version metadata.
1595. **Reopen and inspect exports before reporting success.** Specify normal and failure behavior.
1596. **Reopen and inspect exports before reporting success.** Specify retry, idempotency, and recovery behavior.
1597. **Reopen and inspect exports before reporting success.** Specify user-visible status and feedback.
1598. **Reopen and inspect exports before reporting success.** Specify tests and acceptance evidence.
1599. **Reopen and inspect exports before reporting success.** Specify privacy and rights constraints.
1600. **Reopen and inspect exports before reporting success.** Specify documentation and operational support.

### Database and storage

1601. **Use UUID identifiers for primary records.** Specify the responsible module and owner.
1602. **Use UUID identifiers for primary records.** Specify inputs, outputs, and validation.
1603. **Use UUID identifiers for primary records.** Specify authorization and data boundaries.
1604. **Use UUID identifiers for primary records.** Specify provenance and version metadata.
1605. **Use UUID identifiers for primary records.** Specify normal and failure behavior.
1606. **Use UUID identifiers for primary records.** Specify retry, idempotency, and recovery behavior.
1607. **Use UUID identifiers for primary records.** Specify user-visible status and feedback.
1608. **Use UUID identifiers for primary records.** Specify tests and acceptance evidence.
1609. **Use UUID identifiers for primary records.** Specify privacy and rights constraints.
1610. **Use UUID identifiers for primary records.** Specify documentation and operational support.
1611. **Use foreign keys and database constraints.** Specify the responsible module and owner.
1612. **Use foreign keys and database constraints.** Specify inputs, outputs, and validation.
1613. **Use foreign keys and database constraints.** Specify authorization and data boundaries.
1614. **Use foreign keys and database constraints.** Specify provenance and version metadata.
1615. **Use foreign keys and database constraints.** Specify normal and failure behavior.
1616. **Use foreign keys and database constraints.** Specify retry, idempotency, and recovery behavior.
1617. **Use foreign keys and database constraints.** Specify user-visible status and feedback.
1618. **Use foreign keys and database constraints.** Specify tests and acceptance evidence.
1619. **Use foreign keys and database constraints.** Specify privacy and rights constraints.
1620. **Use foreign keys and database constraints.** Specify documentation and operational support.
1621. **Use migrations under version control.** Specify the responsible module and owner.
1622. **Use migrations under version control.** Specify inputs, outputs, and validation.
1623. **Use migrations under version control.** Specify authorization and data boundaries.
1624. **Use migrations under version control.** Specify provenance and version metadata.
1625. **Use migrations under version control.** Specify normal and failure behavior.
1626. **Use migrations under version control.** Specify retry, idempotency, and recovery behavior.
1627. **Use migrations under version control.** Specify user-visible status and feedback.
1628. **Use migrations under version control.** Specify tests and acceptance evidence.
1629. **Use migrations under version control.** Specify privacy and rights constraints.
1630. **Use migrations under version control.** Specify documentation and operational support.
1631. **Use PostgreSQL for relational project data.** Specify the responsible module and owner.
1632. **Use PostgreSQL for relational project data.** Specify inputs, outputs, and validation.
1633. **Use PostgreSQL for relational project data.** Specify authorization and data boundaries.
1634. **Use PostgreSQL for relational project data.** Specify provenance and version metadata.
1635. **Use PostgreSQL for relational project data.** Specify normal and failure behavior.
1636. **Use PostgreSQL for relational project data.** Specify retry, idempotency, and recovery behavior.
1637. **Use PostgreSQL for relational project data.** Specify user-visible status and feedback.
1638. **Use PostgreSQL for relational project data.** Specify tests and acceptance evidence.
1639. **Use PostgreSQL for relational project data.** Specify privacy and rights constraints.
1640. **Use PostgreSQL for relational project data.** Specify documentation and operational support.
1641. **Use pgvector where vector search is justified.** Specify the responsible module and owner.
1642. **Use pgvector where vector search is justified.** Specify inputs, outputs, and validation.
1643. **Use pgvector where vector search is justified.** Specify authorization and data boundaries.
1644. **Use pgvector where vector search is justified.** Specify provenance and version metadata.
1645. **Use pgvector where vector search is justified.** Specify normal and failure behavior.
1646. **Use pgvector where vector search is justified.** Specify retry, idempotency, and recovery behavior.
1647. **Use pgvector where vector search is justified.** Specify user-visible status and feedback.
1648. **Use pgvector where vector search is justified.** Specify tests and acceptance evidence.
1649. **Use pgvector where vector search is justified.** Specify privacy and rights constraints.
1650. **Use pgvector where vector search is justified.** Specify documentation and operational support.
1651. **Store large files in private object storage.** Specify the responsible module and owner.
1652. **Store large files in private object storage.** Specify inputs, outputs, and validation.
1653. **Store large files in private object storage.** Specify authorization and data boundaries.
1654. **Store large files in private object storage.** Specify provenance and version metadata.
1655. **Store large files in private object storage.** Specify normal and failure behavior.
1656. **Store large files in private object storage.** Specify retry, idempotency, and recovery behavior.
1657. **Store large files in private object storage.** Specify user-visible status and feedback.
1658. **Store large files in private object storage.** Specify tests and acceptance evidence.
1659. **Store large files in private object storage.** Specify privacy and rights constraints.
1660. **Store large files in private object storage.** Specify documentation and operational support.
1661. **Store file metadata and checksums in the database.** Specify the responsible module and owner.
1662. **Store file metadata and checksums in the database.** Specify inputs, outputs, and validation.
1663. **Store file metadata and checksums in the database.** Specify authorization and data boundaries.
1664. **Store file metadata and checksums in the database.** Specify provenance and version metadata.
1665. **Store file metadata and checksums in the database.** Specify normal and failure behavior.
1666. **Store file metadata and checksums in the database.** Specify retry, idempotency, and recovery behavior.
1667. **Store file metadata and checksums in the database.** Specify user-visible status and feedback.
1668. **Store file metadata and checksums in the database.** Specify tests and acceptance evidence.
1669. **Store file metadata and checksums in the database.** Specify privacy and rights constraints.
1670. **Store file metadata and checksums in the database.** Specify documentation and operational support.
1671. **Keep screenplay elements structured.** Specify the responsible module and owner.
1672. **Keep screenplay elements structured.** Specify inputs, outputs, and validation.
1673. **Keep screenplay elements structured.** Specify authorization and data boundaries.
1674. **Keep screenplay elements structured.** Specify provenance and version metadata.
1675. **Keep screenplay elements structured.** Specify normal and failure behavior.
1676. **Keep screenplay elements structured.** Specify retry, idempotency, and recovery behavior.
1677. **Keep screenplay elements structured.** Specify user-visible status and feedback.
1678. **Keep screenplay elements structured.** Specify tests and acceptance evidence.
1679. **Keep screenplay elements structured.** Specify privacy and rights constraints.
1680. **Keep screenplay elements structured.** Specify documentation and operational support.
1681. **Enforce tenant and project isolation.** Specify the responsible module and owner.
1682. **Enforce tenant and project isolation.** Specify inputs, outputs, and validation.
1683. **Enforce tenant and project isolation.** Specify authorization and data boundaries.
1684. **Enforce tenant and project isolation.** Specify provenance and version metadata.
1685. **Enforce tenant and project isolation.** Specify normal and failure behavior.
1686. **Enforce tenant and project isolation.** Specify retry, idempotency, and recovery behavior.
1687. **Enforce tenant and project isolation.** Specify user-visible status and feedback.
1688. **Enforce tenant and project isolation.** Specify tests and acceptance evidence.
1689. **Enforce tenant and project isolation.** Specify privacy and rights constraints.
1690. **Enforce tenant and project isolation.** Specify documentation and operational support.
1691. **Test backup and restore.** Specify the responsible module and owner.
1692. **Test backup and restore.** Specify inputs, outputs, and validation.
1693. **Test backup and restore.** Specify authorization and data boundaries.
1694. **Test backup and restore.** Specify provenance and version metadata.
1695. **Test backup and restore.** Specify normal and failure behavior.
1696. **Test backup and restore.** Specify retry, idempotency, and recovery behavior.
1697. **Test backup and restore.** Specify user-visible status and feedback.
1698. **Test backup and restore.** Specify tests and acceptance evidence.
1699. **Test backup and restore.** Specify privacy and rights constraints.
1700. **Test backup and restore.** Specify documentation and operational support.

### API and backend

1701. **Validate requests and responses with typed schemas.** Specify the responsible module and owner.
1702. **Validate requests and responses with typed schemas.** Specify inputs, outputs, and validation.
1703. **Validate requests and responses with typed schemas.** Specify authorization and data boundaries.
1704. **Validate requests and responses with typed schemas.** Specify provenance and version metadata.
1705. **Validate requests and responses with typed schemas.** Specify normal and failure behavior.
1706. **Validate requests and responses with typed schemas.** Specify retry, idempotency, and recovery behavior.
1707. **Validate requests and responses with typed schemas.** Specify user-visible status and feedback.
1708. **Validate requests and responses with typed schemas.** Specify tests and acceptance evidence.
1709. **Validate requests and responses with typed schemas.** Specify privacy and rights constraints.
1710. **Validate requests and responses with typed schemas.** Specify documentation and operational support.
1711. **Keep business logic out of route handlers.** Specify the responsible module and owner.
1712. **Keep business logic out of route handlers.** Specify inputs, outputs, and validation.
1713. **Keep business logic out of route handlers.** Specify authorization and data boundaries.
1714. **Keep business logic out of route handlers.** Specify provenance and version metadata.
1715. **Keep business logic out of route handlers.** Specify normal and failure behavior.
1716. **Keep business logic out of route handlers.** Specify retry, idempotency, and recovery behavior.
1717. **Keep business logic out of route handlers.** Specify user-visible status and feedback.
1718. **Keep business logic out of route handlers.** Specify tests and acceptance evidence.
1719. **Keep business logic out of route handlers.** Specify privacy and rights constraints.
1720. **Keep business logic out of route handlers.** Specify documentation and operational support.
1721. **Use consistent error contracts.** Specify the responsible module and owner.
1722. **Use consistent error contracts.** Specify inputs, outputs, and validation.
1723. **Use consistent error contracts.** Specify authorization and data boundaries.
1724. **Use consistent error contracts.** Specify provenance and version metadata.
1725. **Use consistent error contracts.** Specify normal and failure behavior.
1726. **Use consistent error contracts.** Specify retry, idempotency, and recovery behavior.
1727. **Use consistent error contracts.** Specify user-visible status and feedback.
1728. **Use consistent error contracts.** Specify tests and acceptance evidence.
1729. **Use consistent error contracts.** Specify privacy and rights constraints.
1730. **Use consistent error contracts.** Specify documentation and operational support.
1731. **Paginate large collections.** Specify the responsible module and owner.
1732. **Paginate large collections.** Specify inputs, outputs, and validation.
1733. **Paginate large collections.** Specify authorization and data boundaries.
1734. **Paginate large collections.** Specify provenance and version metadata.
1735. **Paginate large collections.** Specify normal and failure behavior.
1736. **Paginate large collections.** Specify retry, idempotency, and recovery behavior.
1737. **Paginate large collections.** Specify user-visible status and feedback.
1738. **Paginate large collections.** Specify tests and acceptance evidence.
1739. **Paginate large collections.** Specify privacy and rights constraints.
1740. **Paginate large collections.** Specify documentation and operational support.
1741. **Enforce authorization server-side.** Specify the responsible module and owner.
1742. **Enforce authorization server-side.** Specify inputs, outputs, and validation.
1743. **Enforce authorization server-side.** Specify authorization and data boundaries.
1744. **Enforce authorization server-side.** Specify provenance and version metadata.
1745. **Enforce authorization server-side.** Specify normal and failure behavior.
1746. **Enforce authorization server-side.** Specify retry, idempotency, and recovery behavior.
1747. **Enforce authorization server-side.** Specify user-visible status and feedback.
1748. **Enforce authorization server-side.** Specify tests and acceptance evidence.
1749. **Enforce authorization server-side.** Specify privacy and rights constraints.
1750. **Enforce authorization server-side.** Specify documentation and operational support.
1751. **Use idempotency keys for costly jobs.** Specify the responsible module and owner.
1752. **Use idempotency keys for costly jobs.** Specify inputs, outputs, and validation.
1753. **Use idempotency keys for costly jobs.** Specify authorization and data boundaries.
1754. **Use idempotency keys for costly jobs.** Specify provenance and version metadata.
1755. **Use idempotency keys for costly jobs.** Specify normal and failure behavior.
1756. **Use idempotency keys for costly jobs.** Specify retry, idempotency, and recovery behavior.
1757. **Use idempotency keys for costly jobs.** Specify user-visible status and feedback.
1758. **Use idempotency keys for costly jobs.** Specify tests and acceptance evidence.
1759. **Use idempotency keys for costly jobs.** Specify privacy and rights constraints.
1760. **Use idempotency keys for costly jobs.** Specify documentation and operational support.
1761. **Use request and correlation IDs.** Specify the responsible module and owner.
1762. **Use request and correlation IDs.** Specify inputs, outputs, and validation.
1763. **Use request and correlation IDs.** Specify authorization and data boundaries.
1764. **Use request and correlation IDs.** Specify provenance and version metadata.
1765. **Use request and correlation IDs.** Specify normal and failure behavior.
1766. **Use request and correlation IDs.** Specify retry, idempotency, and recovery behavior.
1767. **Use request and correlation IDs.** Specify user-visible status and feedback.
1768. **Use request and correlation IDs.** Specify tests and acceptance evidence.
1769. **Use request and correlation IDs.** Specify privacy and rights constraints.
1770. **Use request and correlation IDs.** Specify documentation and operational support.
1771. **Run long operations in background workers.** Specify the responsible module and owner.
1772. **Run long operations in background workers.** Specify inputs, outputs, and validation.
1773. **Run long operations in background workers.** Specify authorization and data boundaries.
1774. **Run long operations in background workers.** Specify provenance and version metadata.
1775. **Run long operations in background workers.** Specify normal and failure behavior.
1776. **Run long operations in background workers.** Specify retry, idempotency, and recovery behavior.
1777. **Run long operations in background workers.** Specify user-visible status and feedback.
1778. **Run long operations in background workers.** Specify tests and acceptance evidence.
1779. **Run long operations in background workers.** Specify privacy and rights constraints.
1780. **Run long operations in background workers.** Specify documentation and operational support.
1781. **Document APIs with OpenAPI.** Specify the responsible module and owner.
1782. **Document APIs with OpenAPI.** Specify inputs, outputs, and validation.
1783. **Document APIs with OpenAPI.** Specify authorization and data boundaries.
1784. **Document APIs with OpenAPI.** Specify provenance and version metadata.
1785. **Document APIs with OpenAPI.** Specify normal and failure behavior.
1786. **Document APIs with OpenAPI.** Specify retry, idempotency, and recovery behavior.
1787. **Document APIs with OpenAPI.** Specify user-visible status and feedback.
1788. **Document APIs with OpenAPI.** Specify tests and acceptance evidence.
1789. **Document APIs with OpenAPI.** Specify privacy and rights constraints.
1790. **Document APIs with OpenAPI.** Specify documentation and operational support.
1791. **Test provider timeouts and rate limits.** Specify the responsible module and owner.
1792. **Test provider timeouts and rate limits.** Specify inputs, outputs, and validation.
1793. **Test provider timeouts and rate limits.** Specify authorization and data boundaries.
1794. **Test provider timeouts and rate limits.** Specify provenance and version metadata.
1795. **Test provider timeouts and rate limits.** Specify normal and failure behavior.
1796. **Test provider timeouts and rate limits.** Specify retry, idempotency, and recovery behavior.
1797. **Test provider timeouts and rate limits.** Specify user-visible status and feedback.
1798. **Test provider timeouts and rate limits.** Specify tests and acceptance evidence.
1799. **Test provider timeouts and rate limits.** Specify privacy and rights constraints.
1800. **Test provider timeouts and rate limits.** Specify documentation and operational support.

### Frontend engineering

1801. **Use typed API contracts.** Specify the responsible module and owner.
1802. **Use typed API contracts.** Specify inputs, outputs, and validation.
1803. **Use typed API contracts.** Specify authorization and data boundaries.
1804. **Use typed API contracts.** Specify provenance and version metadata.
1805. **Use typed API contracts.** Specify normal and failure behavior.
1806. **Use typed API contracts.** Specify retry, idempotency, and recovery behavior.
1807. **Use typed API contracts.** Specify user-visible status and feedback.
1808. **Use typed API contracts.** Specify tests and acceptance evidence.
1809. **Use typed API contracts.** Specify privacy and rights constraints.
1810. **Use typed API contracts.** Specify documentation and operational support.
1811. **Separate server state from local editor state.** Specify the responsible module and owner.
1812. **Separate server state from local editor state.** Specify inputs, outputs, and validation.
1813. **Separate server state from local editor state.** Specify authorization and data boundaries.
1814. **Separate server state from local editor state.** Specify provenance and version metadata.
1815. **Separate server state from local editor state.** Specify normal and failure behavior.
1816. **Separate server state from local editor state.** Specify retry, idempotency, and recovery behavior.
1817. **Separate server state from local editor state.** Specify user-visible status and feedback.
1818. **Separate server state from local editor state.** Specify tests and acceptance evidence.
1819. **Separate server state from local editor state.** Specify privacy and rights constraints.
1820. **Separate server state from local editor state.** Specify documentation and operational support.
1821. **Protect authenticated routes.** Specify the responsible module and owner.
1822. **Protect authenticated routes.** Specify inputs, outputs, and validation.
1823. **Protect authenticated routes.** Specify authorization and data boundaries.
1824. **Protect authenticated routes.** Specify provenance and version metadata.
1825. **Protect authenticated routes.** Specify normal and failure behavior.
1826. **Protect authenticated routes.** Specify retry, idempotency, and recovery behavior.
1827. **Protect authenticated routes.** Specify user-visible status and feedback.
1828. **Protect authenticated routes.** Specify tests and acceptance evidence.
1829. **Protect authenticated routes.** Specify privacy and rights constraints.
1830. **Protect authenticated routes.** Specify documentation and operational support.
1831. **Keep secrets out of browser bundles.** Specify the responsible module and owner.
1832. **Keep secrets out of browser bundles.** Specify inputs, outputs, and validation.
1833. **Keep secrets out of browser bundles.** Specify authorization and data boundaries.
1834. **Keep secrets out of browser bundles.** Specify provenance and version metadata.
1835. **Keep secrets out of browser bundles.** Specify normal and failure behavior.
1836. **Keep secrets out of browser bundles.** Specify retry, idempotency, and recovery behavior.
1837. **Keep secrets out of browser bundles.** Specify user-visible status and feedback.
1838. **Keep secrets out of browser bundles.** Specify tests and acceptance evidence.
1839. **Keep secrets out of browser bundles.** Specify privacy and rights constraints.
1840. **Keep secrets out of browser bundles.** Specify documentation and operational support.
1841. **Handle upload progress and cancellation.** Specify the responsible module and owner.
1842. **Handle upload progress and cancellation.** Specify inputs, outputs, and validation.
1843. **Handle upload progress and cancellation.** Specify authorization and data boundaries.
1844. **Handle upload progress and cancellation.** Specify provenance and version metadata.
1845. **Handle upload progress and cancellation.** Specify normal and failure behavior.
1846. **Handle upload progress and cancellation.** Specify retry, idempotency, and recovery behavior.
1847. **Handle upload progress and cancellation.** Specify user-visible status and feedback.
1848. **Handle upload progress and cancellation.** Specify tests and acceptance evidence.
1849. **Handle upload progress and cancellation.** Specify privacy and rights constraints.
1850. **Handle upload progress and cancellation.** Specify documentation and operational support.
1851. **Handle reconnect and refresh safely.** Specify the responsible module and owner.
1852. **Handle reconnect and refresh safely.** Specify inputs, outputs, and validation.
1853. **Handle reconnect and refresh safely.** Specify authorization and data boundaries.
1854. **Handle reconnect and refresh safely.** Specify provenance and version metadata.
1855. **Handle reconnect and refresh safely.** Specify normal and failure behavior.
1856. **Handle reconnect and refresh safely.** Specify retry, idempotency, and recovery behavior.
1857. **Handle reconnect and refresh safely.** Specify user-visible status and feedback.
1858. **Handle reconnect and refresh safely.** Specify tests and acceptance evidence.
1859. **Handle reconnect and refresh safely.** Specify privacy and rights constraints.
1860. **Handle reconnect and refresh safely.** Specify documentation and operational support.
1861. **Prevent stale data from overwriting newer edits.** Specify the responsible module and owner.
1862. **Prevent stale data from overwriting newer edits.** Specify inputs, outputs, and validation.
1863. **Prevent stale data from overwriting newer edits.** Specify authorization and data boundaries.
1864. **Prevent stale data from overwriting newer edits.** Specify provenance and version metadata.
1865. **Prevent stale data from overwriting newer edits.** Specify normal and failure behavior.
1866. **Prevent stale data from overwriting newer edits.** Specify retry, idempotency, and recovery behavior.
1867. **Prevent stale data from overwriting newer edits.** Specify user-visible status and feedback.
1868. **Prevent stale data from overwriting newer edits.** Specify tests and acceptance evidence.
1869. **Prevent stale data from overwriting newer edits.** Specify privacy and rights constraints.
1870. **Prevent stale data from overwriting newer edits.** Specify documentation and operational support.
1871. **Provide accessible error messages.** Specify the responsible module and owner.
1872. **Provide accessible error messages.** Specify inputs, outputs, and validation.
1873. **Provide accessible error messages.** Specify authorization and data boundaries.
1874. **Provide accessible error messages.** Specify provenance and version metadata.
1875. **Provide accessible error messages.** Specify normal and failure behavior.
1876. **Provide accessible error messages.** Specify retry, idempotency, and recovery behavior.
1877. **Provide accessible error messages.** Specify user-visible status and feedback.
1878. **Provide accessible error messages.** Specify tests and acceptance evidence.
1879. **Provide accessible error messages.** Specify privacy and rights constraints.
1880. **Provide accessible error messages.** Specify documentation and operational support.
1881. **Test large screenplay performance.** Specify the responsible module and owner.
1882. **Test large screenplay performance.** Specify inputs, outputs, and validation.
1883. **Test large screenplay performance.** Specify authorization and data boundaries.
1884. **Test large screenplay performance.** Specify provenance and version metadata.
1885. **Test large screenplay performance.** Specify normal and failure behavior.
1886. **Test large screenplay performance.** Specify retry, idempotency, and recovery behavior.
1887. **Test large screenplay performance.** Specify user-visible status and feedback.
1888. **Test large screenplay performance.** Specify tests and acceptance evidence.
1889. **Test large screenplay performance.** Specify privacy and rights constraints.
1890. **Test large screenplay performance.** Specify documentation and operational support.
1891. **Test critical journeys end to end.** Specify the responsible module and owner.
1892. **Test critical journeys end to end.** Specify inputs, outputs, and validation.
1893. **Test critical journeys end to end.** Specify authorization and data boundaries.
1894. **Test critical journeys end to end.** Specify provenance and version metadata.
1895. **Test critical journeys end to end.** Specify normal and failure behavior.
1896. **Test critical journeys end to end.** Specify retry, idempotency, and recovery behavior.
1897. **Test critical journeys end to end.** Specify user-visible status and feedback.
1898. **Test critical journeys end to end.** Specify tests and acceptance evidence.
1899. **Test critical journeys end to end.** Specify privacy and rights constraints.
1900. **Test critical journeys end to end.** Specify documentation and operational support.

### AI provider governance

1901. **Use provider-neutral model interfaces.** Specify the responsible module and owner.
1902. **Use provider-neutral model interfaces.** Specify inputs, outputs, and validation.
1903. **Use provider-neutral model interfaces.** Specify authorization and data boundaries.
1904. **Use provider-neutral model interfaces.** Specify provenance and version metadata.
1905. **Use provider-neutral model interfaces.** Specify normal and failure behavior.
1906. **Use provider-neutral model interfaces.** Specify retry, idempotency, and recovery behavior.
1907. **Use provider-neutral model interfaces.** Specify user-visible status and feedback.
1908. **Use provider-neutral model interfaces.** Specify tests and acceptance evidence.
1909. **Use provider-neutral model interfaces.** Specify privacy and rights constraints.
1910. **Use provider-neutral model interfaces.** Specify documentation and operational support.
1911. **Store provider and model identifiers.** Specify the responsible module and owner.
1912. **Store provider and model identifiers.** Specify inputs, outputs, and validation.
1913. **Store provider and model identifiers.** Specify authorization and data boundaries.
1914. **Store provider and model identifiers.** Specify provenance and version metadata.
1915. **Store provider and model identifiers.** Specify normal and failure behavior.
1916. **Store provider and model identifiers.** Specify retry, idempotency, and recovery behavior.
1917. **Store provider and model identifiers.** Specify user-visible status and feedback.
1918. **Store provider and model identifiers.** Specify tests and acceptance evidence.
1919. **Store provider and model identifiers.** Specify privacy and rights constraints.
1920. **Store provider and model identifiers.** Specify documentation and operational support.
1921. **Version prompts and output schemas.** Specify the responsible module and owner.
1922. **Version prompts and output schemas.** Specify inputs, outputs, and validation.
1923. **Version prompts and output schemas.** Specify authorization and data boundaries.
1924. **Version prompts and output schemas.** Specify provenance and version metadata.
1925. **Version prompts and output schemas.** Specify normal and failure behavior.
1926. **Version prompts and output schemas.** Specify retry, idempotency, and recovery behavior.
1927. **Version prompts and output schemas.** Specify user-visible status and feedback.
1928. **Version prompts and output schemas.** Specify tests and acceptance evidence.
1929. **Version prompts and output schemas.** Specify privacy and rights constraints.
1930. **Version prompts and output schemas.** Specify documentation and operational support.
1931. **Validate all model output locally.** Specify the responsible module and owner.
1932. **Validate all model output locally.** Specify inputs, outputs, and validation.
1933. **Validate all model output locally.** Specify authorization and data boundaries.
1934. **Validate all model output locally.** Specify provenance and version metadata.
1935. **Validate all model output locally.** Specify normal and failure behavior.
1936. **Validate all model output locally.** Specify retry, idempotency, and recovery behavior.
1937. **Validate all model output locally.** Specify user-visible status and feedback.
1938. **Validate all model output locally.** Specify tests and acceptance evidence.
1939. **Validate all model output locally.** Specify privacy and rights constraints.
1940. **Validate all model output locally.** Specify documentation and operational support.
1941. **Use bounded retry and repair policies.** Specify the responsible module and owner.
1942. **Use bounded retry and repair policies.** Specify inputs, outputs, and validation.
1943. **Use bounded retry and repair policies.** Specify authorization and data boundaries.
1944. **Use bounded retry and repair policies.** Specify provenance and version metadata.
1945. **Use bounded retry and repair policies.** Specify normal and failure behavior.
1946. **Use bounded retry and repair policies.** Specify retry, idempotency, and recovery behavior.
1947. **Use bounded retry and repair policies.** Specify user-visible status and feedback.
1948. **Use bounded retry and repair policies.** Specify tests and acceptance evidence.
1949. **Use bounded retry and repair policies.** Specify privacy and rights constraints.
1950. **Use bounded retry and repair policies.** Specify documentation and operational support.
1951. **Capture token usage and estimated cost.** Specify the responsible module and owner.
1952. **Capture token usage and estimated cost.** Specify inputs, outputs, and validation.
1953. **Capture token usage and estimated cost.** Specify authorization and data boundaries.
1954. **Capture token usage and estimated cost.** Specify provenance and version metadata.
1955. **Capture token usage and estimated cost.** Specify normal and failure behavior.
1956. **Capture token usage and estimated cost.** Specify retry, idempotency, and recovery behavior.
1957. **Capture token usage and estimated cost.** Specify user-visible status and feedback.
1958. **Capture token usage and estimated cost.** Specify tests and acceptance evidence.
1959. **Capture token usage and estimated cost.** Specify privacy and rights constraints.
1960. **Capture token usage and estimated cost.** Specify documentation and operational support.
1961. **Keep provider secrets server-side.** Specify the responsible module and owner.
1962. **Keep provider secrets server-side.** Specify inputs, outputs, and validation.
1963. **Keep provider secrets server-side.** Specify authorization and data boundaries.
1964. **Keep provider secrets server-side.** Specify provenance and version metadata.
1965. **Keep provider secrets server-side.** Specify normal and failure behavior.
1966. **Keep provider secrets server-side.** Specify retry, idempotency, and recovery behavior.
1967. **Keep provider secrets server-side.** Specify user-visible status and feedback.
1968. **Keep provider secrets server-side.** Specify tests and acceptance evidence.
1969. **Keep provider secrets server-side.** Specify privacy and rights constraints.
1970. **Keep provider secrets server-side.** Specify documentation and operational support.
1971. **Document provider retention and training settings.** Specify the responsible module and owner.
1972. **Document provider retention and training settings.** Specify inputs, outputs, and validation.
1973. **Document provider retention and training settings.** Specify authorization and data boundaries.
1974. **Document provider retention and training settings.** Specify provenance and version metadata.
1975. **Document provider retention and training settings.** Specify normal and failure behavior.
1976. **Document provider retention and training settings.** Specify retry, idempotency, and recovery behavior.
1977. **Document provider retention and training settings.** Specify user-visible status and feedback.
1978. **Document provider retention and training settings.** Specify tests and acceptance evidence.
1979. **Document provider retention and training settings.** Specify privacy and rights constraints.
1980. **Document provider retention and training settings.** Specify documentation and operational support.
1981. **Do not expose private chain-of-thought.** Specify the responsible module and owner.
1982. **Do not expose private chain-of-thought.** Specify inputs, outputs, and validation.
1983. **Do not expose private chain-of-thought.** Specify authorization and data boundaries.
1984. **Do not expose private chain-of-thought.** Specify provenance and version metadata.
1985. **Do not expose private chain-of-thought.** Specify normal and failure behavior.
1986. **Do not expose private chain-of-thought.** Specify retry, idempotency, and recovery behavior.
1987. **Do not expose private chain-of-thought.** Specify user-visible status and feedback.
1988. **Do not expose private chain-of-thought.** Specify tests and acceptance evidence.
1989. **Do not expose private chain-of-thought.** Specify privacy and rights constraints.
1990. **Do not expose private chain-of-thought.** Specify documentation and operational support.
1991. **Evaluate model changes before deployment.** Specify the responsible module and owner.
1992. **Evaluate model changes before deployment.** Specify inputs, outputs, and validation.
1993. **Evaluate model changes before deployment.** Specify authorization and data boundaries.
1994. **Evaluate model changes before deployment.** Specify provenance and version metadata.
1995. **Evaluate model changes before deployment.** Specify normal and failure behavior.
1996. **Evaluate model changes before deployment.** Specify retry, idempotency, and recovery behavior.
1997. **Evaluate model changes before deployment.** Specify user-visible status and feedback.
1998. **Evaluate model changes before deployment.** Specify tests and acceptance evidence.
1999. **Evaluate model changes before deployment.** Specify privacy and rights constraints.
2000. **Evaluate model changes before deployment.** Specify documentation and operational support.

### Security and privacy

2001. **Hash passwords using maintained authentication libraries.** Specify the responsible module and owner.
2002. **Hash passwords using maintained authentication libraries.** Specify inputs, outputs, and validation.
2003. **Hash passwords using maintained authentication libraries.** Specify authorization and data boundaries.
2004. **Hash passwords using maintained authentication libraries.** Specify provenance and version metadata.
2005. **Hash passwords using maintained authentication libraries.** Specify normal and failure behavior.
2006. **Hash passwords using maintained authentication libraries.** Specify retry, idempotency, and recovery behavior.
2007. **Hash passwords using maintained authentication libraries.** Specify user-visible status and feedback.
2008. **Hash passwords using maintained authentication libraries.** Specify tests and acceptance evidence.
2009. **Hash passwords using maintained authentication libraries.** Specify privacy and rights constraints.
2010. **Hash passwords using maintained authentication libraries.** Specify documentation and operational support.
2011. **Use least-privilege service credentials.** Specify the responsible module and owner.
2012. **Use least-privilege service credentials.** Specify inputs, outputs, and validation.
2013. **Use least-privilege service credentials.** Specify authorization and data boundaries.
2014. **Use least-privilege service credentials.** Specify provenance and version metadata.
2015. **Use least-privilege service credentials.** Specify normal and failure behavior.
2016. **Use least-privilege service credentials.** Specify retry, idempotency, and recovery behavior.
2017. **Use least-privilege service credentials.** Specify user-visible status and feedback.
2018. **Use least-privilege service credentials.** Specify tests and acceptance evidence.
2019. **Use least-privilege service credentials.** Specify privacy and rights constraints.
2020. **Use least-privilege service credentials.** Specify documentation and operational support.
2021. **Encrypt network traffic.** Specify the responsible module and owner.
2022. **Encrypt network traffic.** Specify inputs, outputs, and validation.
2023. **Encrypt network traffic.** Specify authorization and data boundaries.
2024. **Encrypt network traffic.** Specify provenance and version metadata.
2025. **Encrypt network traffic.** Specify normal and failure behavior.
2026. **Encrypt network traffic.** Specify retry, idempotency, and recovery behavior.
2027. **Encrypt network traffic.** Specify user-visible status and feedback.
2028. **Encrypt network traffic.** Specify tests and acceptance evidence.
2029. **Encrypt network traffic.** Specify privacy and rights constraints.
2030. **Encrypt network traffic.** Specify documentation and operational support.
2031. **Keep object storage private.** Specify the responsible module and owner.
2032. **Keep object storage private.** Specify inputs, outputs, and validation.
2033. **Keep object storage private.** Specify authorization and data boundaries.
2034. **Keep object storage private.** Specify provenance and version metadata.
2035. **Keep object storage private.** Specify normal and failure behavior.
2036. **Keep object storage private.** Specify retry, idempotency, and recovery behavior.
2037. **Keep object storage private.** Specify user-visible status and feedback.
2038. **Keep object storage private.** Specify tests and acceptance evidence.
2039. **Keep object storage private.** Specify privacy and rights constraints.
2040. **Keep object storage private.** Specify documentation and operational support.
2041. **Protect against cross-tenant access.** Specify the responsible module and owner.
2042. **Protect against cross-tenant access.** Specify inputs, outputs, and validation.
2043. **Protect against cross-tenant access.** Specify authorization and data boundaries.
2044. **Protect against cross-tenant access.** Specify provenance and version metadata.
2045. **Protect against cross-tenant access.** Specify normal and failure behavior.
2046. **Protect against cross-tenant access.** Specify retry, idempotency, and recovery behavior.
2047. **Protect against cross-tenant access.** Specify user-visible status and feedback.
2048. **Protect against cross-tenant access.** Specify tests and acceptance evidence.
2049. **Protect against cross-tenant access.** Specify privacy and rights constraints.
2050. **Protect against cross-tenant access.** Specify documentation and operational support.
2051. **Protect against malicious document files.** Specify the responsible module and owner.
2052. **Protect against malicious document files.** Specify inputs, outputs, and validation.
2053. **Protect against malicious document files.** Specify authorization and data boundaries.
2054. **Protect against malicious document files.** Specify provenance and version metadata.
2055. **Protect against malicious document files.** Specify normal and failure behavior.
2056. **Protect against malicious document files.** Specify retry, idempotency, and recovery behavior.
2057. **Protect against malicious document files.** Specify user-visible status and feedback.
2058. **Protect against malicious document files.** Specify tests and acceptance evidence.
2059. **Protect against malicious document files.** Specify privacy and rights constraints.
2060. **Protect against malicious document files.** Specify documentation and operational support.
2061. **Protect against prompt injection in documents.** Specify the responsible module and owner.
2062. **Protect against prompt injection in documents.** Specify inputs, outputs, and validation.
2063. **Protect against prompt injection in documents.** Specify authorization and data boundaries.
2064. **Protect against prompt injection in documents.** Specify provenance and version metadata.
2065. **Protect against prompt injection in documents.** Specify normal and failure behavior.
2066. **Protect against prompt injection in documents.** Specify retry, idempotency, and recovery behavior.
2067. **Protect against prompt injection in documents.** Specify user-visible status and feedback.
2068. **Protect against prompt injection in documents.** Specify tests and acceptance evidence.
2069. **Protect against prompt injection in documents.** Specify privacy and rights constraints.
2070. **Protect against prompt injection in documents.** Specify documentation and operational support.
2071. **Redact secrets and story content from logs.** Specify the responsible module and owner.
2072. **Redact secrets and story content from logs.** Specify inputs, outputs, and validation.
2073. **Redact secrets and story content from logs.** Specify authorization and data boundaries.
2074. **Redact secrets and story content from logs.** Specify provenance and version metadata.
2075. **Redact secrets and story content from logs.** Specify normal and failure behavior.
2076. **Redact secrets and story content from logs.** Specify retry, idempotency, and recovery behavior.
2077. **Redact secrets and story content from logs.** Specify user-visible status and feedback.
2078. **Redact secrets and story content from logs.** Specify tests and acceptance evidence.
2079. **Redact secrets and story content from logs.** Specify privacy and rights constraints.
2080. **Redact secrets and story content from logs.** Specify documentation and operational support.
2081. **Provide deletion and data export workflows.** Specify the responsible module and owner.
2082. **Provide deletion and data export workflows.** Specify inputs, outputs, and validation.
2083. **Provide deletion and data export workflows.** Specify authorization and data boundaries.
2084. **Provide deletion and data export workflows.** Specify provenance and version metadata.
2085. **Provide deletion and data export workflows.** Specify normal and failure behavior.
2086. **Provide deletion and data export workflows.** Specify retry, idempotency, and recovery behavior.
2087. **Provide deletion and data export workflows.** Specify user-visible status and feedback.
2088. **Provide deletion and data export workflows.** Specify tests and acceptance evidence.
2089. **Provide deletion and data export workflows.** Specify privacy and rights constraints.
2090. **Provide deletion and data export workflows.** Specify documentation and operational support.
2091. **Audit privileged access.** Specify the responsible module and owner.
2092. **Audit privileged access.** Specify inputs, outputs, and validation.
2093. **Audit privileged access.** Specify authorization and data boundaries.
2094. **Audit privileged access.** Specify provenance and version metadata.
2095. **Audit privileged access.** Specify normal and failure behavior.
2096. **Audit privileged access.** Specify retry, idempotency, and recovery behavior.
2097. **Audit privileged access.** Specify user-visible status and feedback.
2098. **Audit privileged access.** Specify tests and acceptance evidence.
2099. **Audit privileged access.** Specify privacy and rights constraints.
2100. **Audit privileged access.** Specify documentation and operational support.

### Testing and evaluation

2101. **Write unit tests for domain rules.** Specify the responsible module and owner.
2102. **Write unit tests for domain rules.** Specify inputs, outputs, and validation.
2103. **Write unit tests for domain rules.** Specify authorization and data boundaries.
2104. **Write unit tests for domain rules.** Specify provenance and version metadata.
2105. **Write unit tests for domain rules.** Specify normal and failure behavior.
2106. **Write unit tests for domain rules.** Specify retry, idempotency, and recovery behavior.
2107. **Write unit tests for domain rules.** Specify user-visible status and feedback.
2108. **Write unit tests for domain rules.** Specify tests and acceptance evidence.
2109. **Write unit tests for domain rules.** Specify privacy and rights constraints.
2110. **Write unit tests for domain rules.** Specify documentation and operational support.
2111. **Write integration tests for persistence.** Specify the responsible module and owner.
2112. **Write integration tests for persistence.** Specify inputs, outputs, and validation.
2113. **Write integration tests for persistence.** Specify authorization and data boundaries.
2114. **Write integration tests for persistence.** Specify provenance and version metadata.
2115. **Write integration tests for persistence.** Specify normal and failure behavior.
2116. **Write integration tests for persistence.** Specify retry, idempotency, and recovery behavior.
2117. **Write integration tests for persistence.** Specify user-visible status and feedback.
2118. **Write integration tests for persistence.** Specify tests and acceptance evidence.
2119. **Write integration tests for persistence.** Specify privacy and rights constraints.
2120. **Write integration tests for persistence.** Specify documentation and operational support.
2121. **Write API authorization tests.** Specify the responsible module and owner.
2122. **Write API authorization tests.** Specify inputs, outputs, and validation.
2123. **Write API authorization tests.** Specify authorization and data boundaries.
2124. **Write API authorization tests.** Specify provenance and version metadata.
2125. **Write API authorization tests.** Specify normal and failure behavior.
2126. **Write API authorization tests.** Specify retry, idempotency, and recovery behavior.
2127. **Write API authorization tests.** Specify user-visible status and feedback.
2128. **Write API authorization tests.** Specify tests and acceptance evidence.
2129. **Write API authorization tests.** Specify privacy and rights constraints.
2130. **Write API authorization tests.** Specify documentation and operational support.
2131. **Write document parser fixtures.** Specify the responsible module and owner.
2132. **Write document parser fixtures.** Specify inputs, outputs, and validation.
2133. **Write document parser fixtures.** Specify authorization and data boundaries.
2134. **Write document parser fixtures.** Specify provenance and version metadata.
2135. **Write document parser fixtures.** Specify normal and failure behavior.
2136. **Write document parser fixtures.** Specify retry, idempotency, and recovery behavior.
2137. **Write document parser fixtures.** Specify user-visible status and feedback.
2138. **Write document parser fixtures.** Specify tests and acceptance evidence.
2139. **Write document parser fixtures.** Specify privacy and rights constraints.
2140. **Write document parser fixtures.** Specify documentation and operational support.
2141. **Write multilingual rendering fixtures.** Specify the responsible module and owner.
2142. **Write multilingual rendering fixtures.** Specify inputs, outputs, and validation.
2143. **Write multilingual rendering fixtures.** Specify authorization and data boundaries.
2144. **Write multilingual rendering fixtures.** Specify provenance and version metadata.
2145. **Write multilingual rendering fixtures.** Specify normal and failure behavior.
2146. **Write multilingual rendering fixtures.** Specify retry, idempotency, and recovery behavior.
2147. **Write multilingual rendering fixtures.** Specify user-visible status and feedback.
2148. **Write multilingual rendering fixtures.** Specify tests and acceptance evidence.
2149. **Write multilingual rendering fixtures.** Specify privacy and rights constraints.
2150. **Write multilingual rendering fixtures.** Specify documentation and operational support.
2151. **Write retrieval relevance tests.** Specify the responsible module and owner.
2152. **Write retrieval relevance tests.** Specify inputs, outputs, and validation.
2153. **Write retrieval relevance tests.** Specify authorization and data boundaries.
2154. **Write retrieval relevance tests.** Specify provenance and version metadata.
2155. **Write retrieval relevance tests.** Specify normal and failure behavior.
2156. **Write retrieval relevance tests.** Specify retry, idempotency, and recovery behavior.
2157. **Write retrieval relevance tests.** Specify user-visible status and feedback.
2158. **Write retrieval relevance tests.** Specify tests and acceptance evidence.
2159. **Write retrieval relevance tests.** Specify privacy and rights constraints.
2160. **Write retrieval relevance tests.** Specify documentation and operational support.
2161. **Write story extraction gold tests.** Specify the responsible module and owner.
2162. **Write story extraction gold tests.** Specify inputs, outputs, and validation.
2163. **Write story extraction gold tests.** Specify authorization and data boundaries.
2164. **Write story extraction gold tests.** Specify provenance and version metadata.
2165. **Write story extraction gold tests.** Specify normal and failure behavior.
2166. **Write story extraction gold tests.** Specify retry, idempotency, and recovery behavior.
2167. **Write story extraction gold tests.** Specify user-visible status and feedback.
2168. **Write story extraction gold tests.** Specify tests and acceptance evidence.
2169. **Write story extraction gold tests.** Specify privacy and rights constraints.
2170. **Write story extraction gold tests.** Specify documentation and operational support.
2171. **Write generation regression tests.** Specify the responsible module and owner.
2172. **Write generation regression tests.** Specify inputs, outputs, and validation.
2173. **Write generation regression tests.** Specify authorization and data boundaries.
2174. **Write generation regression tests.** Specify provenance and version metadata.
2175. **Write generation regression tests.** Specify normal and failure behavior.
2176. **Write generation regression tests.** Specify retry, idempotency, and recovery behavior.
2177. **Write generation regression tests.** Specify user-visible status and feedback.
2178. **Write generation regression tests.** Specify tests and acceptance evidence.
2179. **Write generation regression tests.** Specify privacy and rights constraints.
2180. **Write generation regression tests.** Specify documentation and operational support.
2181. **Write continuity challenge tests.** Specify the responsible module and owner.
2182. **Write continuity challenge tests.** Specify inputs, outputs, and validation.
2183. **Write continuity challenge tests.** Specify authorization and data boundaries.
2184. **Write continuity challenge tests.** Specify provenance and version metadata.
2185. **Write continuity challenge tests.** Specify normal and failure behavior.
2186. **Write continuity challenge tests.** Specify retry, idempotency, and recovery behavior.
2187. **Write continuity challenge tests.** Specify user-visible status and feedback.
2188. **Write continuity challenge tests.** Specify tests and acceptance evidence.
2189. **Write continuity challenge tests.** Specify privacy and rights constraints.
2190. **Write continuity challenge tests.** Specify documentation and operational support.
2191. **Write export reopening and visual tests.** Specify the responsible module and owner.
2192. **Write export reopening and visual tests.** Specify inputs, outputs, and validation.
2193. **Write export reopening and visual tests.** Specify authorization and data boundaries.
2194. **Write export reopening and visual tests.** Specify provenance and version metadata.
2195. **Write export reopening and visual tests.** Specify normal and failure behavior.
2196. **Write export reopening and visual tests.** Specify retry, idempotency, and recovery behavior.
2197. **Write export reopening and visual tests.** Specify user-visible status and feedback.
2198. **Write export reopening and visual tests.** Specify tests and acceptance evidence.
2199. **Write export reopening and visual tests.** Specify privacy and rights constraints.
2200. **Write export reopening and visual tests.** Specify documentation and operational support.

### Operations and deployment

2201. **Use reproducible local development containers.** Specify the responsible module and owner.
2202. **Use reproducible local development containers.** Specify inputs, outputs, and validation.
2203. **Use reproducible local development containers.** Specify authorization and data boundaries.
2204. **Use reproducible local development containers.** Specify provenance and version metadata.
2205. **Use reproducible local development containers.** Specify normal and failure behavior.
2206. **Use reproducible local development containers.** Specify retry, idempotency, and recovery behavior.
2207. **Use reproducible local development containers.** Specify user-visible status and feedback.
2208. **Use reproducible local development containers.** Specify tests and acceptance evidence.
2209. **Use reproducible local development containers.** Specify privacy and rights constraints.
2210. **Use reproducible local development containers.** Specify documentation and operational support.
2211. **Separate development, staging, and production.** Specify the responsible module and owner.
2212. **Separate development, staging, and production.** Specify inputs, outputs, and validation.
2213. **Separate development, staging, and production.** Specify authorization and data boundaries.
2214. **Separate development, staging, and production.** Specify provenance and version metadata.
2215. **Separate development, staging, and production.** Specify normal and failure behavior.
2216. **Separate development, staging, and production.** Specify retry, idempotency, and recovery behavior.
2217. **Separate development, staging, and production.** Specify user-visible status and feedback.
2218. **Separate development, staging, and production.** Specify tests and acceptance evidence.
2219. **Separate development, staging, and production.** Specify privacy and rights constraints.
2220. **Separate development, staging, and production.** Specify documentation and operational support.
2221. **Validate environment configuration at startup.** Specify the responsible module and owner.
2222. **Validate environment configuration at startup.** Specify inputs, outputs, and validation.
2223. **Validate environment configuration at startup.** Specify authorization and data boundaries.
2224. **Validate environment configuration at startup.** Specify provenance and version metadata.
2225. **Validate environment configuration at startup.** Specify normal and failure behavior.
2226. **Validate environment configuration at startup.** Specify retry, idempotency, and recovery behavior.
2227. **Validate environment configuration at startup.** Specify user-visible status and feedback.
2228. **Validate environment configuration at startup.** Specify tests and acceptance evidence.
2229. **Validate environment configuration at startup.** Specify privacy and rights constraints.
2230. **Validate environment configuration at startup.** Specify documentation and operational support.
2231. **Monitor API latency and error rates.** Specify the responsible module and owner.
2232. **Monitor API latency and error rates.** Specify inputs, outputs, and validation.
2233. **Monitor API latency and error rates.** Specify authorization and data boundaries.
2234. **Monitor API latency and error rates.** Specify provenance and version metadata.
2235. **Monitor API latency and error rates.** Specify normal and failure behavior.
2236. **Monitor API latency and error rates.** Specify retry, idempotency, and recovery behavior.
2237. **Monitor API latency and error rates.** Specify user-visible status and feedback.
2238. **Monitor API latency and error rates.** Specify tests and acceptance evidence.
2239. **Monitor API latency and error rates.** Specify privacy and rights constraints.
2240. **Monitor API latency and error rates.** Specify documentation and operational support.
2241. **Monitor background queue depth.** Specify the responsible module and owner.
2242. **Monitor background queue depth.** Specify inputs, outputs, and validation.
2243. **Monitor background queue depth.** Specify authorization and data boundaries.
2244. **Monitor background queue depth.** Specify provenance and version metadata.
2245. **Monitor background queue depth.** Specify normal and failure behavior.
2246. **Monitor background queue depth.** Specify retry, idempotency, and recovery behavior.
2247. **Monitor background queue depth.** Specify user-visible status and feedback.
2248. **Monitor background queue depth.** Specify tests and acceptance evidence.
2249. **Monitor background queue depth.** Specify privacy and rights constraints.
2250. **Monitor background queue depth.** Specify documentation and operational support.
2251. **Monitor ingestion and export failures.** Specify the responsible module and owner.
2252. **Monitor ingestion and export failures.** Specify inputs, outputs, and validation.
2253. **Monitor ingestion and export failures.** Specify authorization and data boundaries.
2254. **Monitor ingestion and export failures.** Specify provenance and version metadata.
2255. **Monitor ingestion and export failures.** Specify normal and failure behavior.
2256. **Monitor ingestion and export failures.** Specify retry, idempotency, and recovery behavior.
2257. **Monitor ingestion and export failures.** Specify user-visible status and feedback.
2258. **Monitor ingestion and export failures.** Specify tests and acceptance evidence.
2259. **Monitor ingestion and export failures.** Specify privacy and rights constraints.
2260. **Monitor ingestion and export failures.** Specify documentation and operational support.
2261. **Monitor model usage and cost.** Specify the responsible module and owner.
2262. **Monitor model usage and cost.** Specify inputs, outputs, and validation.
2263. **Monitor model usage and cost.** Specify authorization and data boundaries.
2264. **Monitor model usage and cost.** Specify provenance and version metadata.
2265. **Monitor model usage and cost.** Specify normal and failure behavior.
2266. **Monitor model usage and cost.** Specify retry, idempotency, and recovery behavior.
2267. **Monitor model usage and cost.** Specify user-visible status and feedback.
2268. **Monitor model usage and cost.** Specify tests and acceptance evidence.
2269. **Monitor model usage and cost.** Specify privacy and rights constraints.
2270. **Monitor model usage and cost.** Specify documentation and operational support.
2271. **Define backup and restore procedures.** Specify the responsible module and owner.
2272. **Define backup and restore procedures.** Specify inputs, outputs, and validation.
2273. **Define backup and restore procedures.** Specify authorization and data boundaries.
2274. **Define backup and restore procedures.** Specify provenance and version metadata.
2275. **Define backup and restore procedures.** Specify normal and failure behavior.
2276. **Define backup and restore procedures.** Specify retry, idempotency, and recovery behavior.
2277. **Define backup and restore procedures.** Specify user-visible status and feedback.
2278. **Define backup and restore procedures.** Specify tests and acceptance evidence.
2279. **Define backup and restore procedures.** Specify privacy and rights constraints.
2280. **Define backup and restore procedures.** Specify documentation and operational support.
2281. **Define deployment rollback.** Specify the responsible module and owner.
2282. **Define deployment rollback.** Specify inputs, outputs, and validation.
2283. **Define deployment rollback.** Specify authorization and data boundaries.
2284. **Define deployment rollback.** Specify provenance and version metadata.
2285. **Define deployment rollback.** Specify normal and failure behavior.
2286. **Define deployment rollback.** Specify retry, idempotency, and recovery behavior.
2287. **Define deployment rollback.** Specify user-visible status and feedback.
2288. **Define deployment rollback.** Specify tests and acceptance evidence.
2289. **Define deployment rollback.** Specify privacy and rights constraints.
2290. **Define deployment rollback.** Specify documentation and operational support.
2291. **Document operational runbooks.** Specify the responsible module and owner.
2292. **Document operational runbooks.** Specify inputs, outputs, and validation.
2293. **Document operational runbooks.** Specify authorization and data boundaries.
2294. **Document operational runbooks.** Specify provenance and version metadata.
2295. **Document operational runbooks.** Specify normal and failure behavior.
2296. **Document operational runbooks.** Specify retry, idempotency, and recovery behavior.
2297. **Document operational runbooks.** Specify user-visible status and feedback.
2298. **Document operational runbooks.** Specify tests and acceptance evidence.
2299. **Document operational runbooks.** Specify privacy and rights constraints.
2300. **Document operational runbooks.** Specify documentation and operational support.

### Claude Code workflow

2301. **Inspect the repository before changing files.** Specify the responsible module and owner.
2302. **Inspect the repository before changing files.** Specify inputs, outputs, and validation.
2303. **Inspect the repository before changing files.** Specify authorization and data boundaries.
2304. **Inspect the repository before changing files.** Specify provenance and version metadata.
2305. **Inspect the repository before changing files.** Specify normal and failure behavior.
2306. **Inspect the repository before changing files.** Specify retry, idempotency, and recovery behavior.
2307. **Inspect the repository before changing files.** Specify user-visible status and feedback.
2308. **Inspect the repository before changing files.** Specify tests and acceptance evidence.
2309. **Inspect the repository before changing files.** Specify privacy and rights constraints.
2310. **Inspect the repository before changing files.** Specify documentation and operational support.
2311. **Read existing instructions and status documents.** Specify the responsible module and owner.
2312. **Read existing instructions and status documents.** Specify inputs, outputs, and validation.
2313. **Read existing instructions and status documents.** Specify authorization and data boundaries.
2314. **Read existing instructions and status documents.** Specify provenance and version metadata.
2315. **Read existing instructions and status documents.** Specify normal and failure behavior.
2316. **Read existing instructions and status documents.** Specify retry, idempotency, and recovery behavior.
2317. **Read existing instructions and status documents.** Specify user-visible status and feedback.
2318. **Read existing instructions and status documents.** Specify tests and acceptance evidence.
2319. **Read existing instructions and status documents.** Specify privacy and rights constraints.
2320. **Read existing instructions and status documents.** Specify documentation and operational support.
2321. **Preserve uncommitted user changes.** Specify the responsible module and owner.
2322. **Preserve uncommitted user changes.** Specify inputs, outputs, and validation.
2323. **Preserve uncommitted user changes.** Specify authorization and data boundaries.
2324. **Preserve uncommitted user changes.** Specify provenance and version metadata.
2325. **Preserve uncommitted user changes.** Specify normal and failure behavior.
2326. **Preserve uncommitted user changes.** Specify retry, idempotency, and recovery behavior.
2327. **Preserve uncommitted user changes.** Specify user-visible status and feedback.
2328. **Preserve uncommitted user changes.** Specify tests and acceptance evidence.
2329. **Preserve uncommitted user changes.** Specify privacy and rights constraints.
2330. **Preserve uncommitted user changes.** Specify documentation and operational support.
2331. **Identify conflicts with the current implementation.** Specify the responsible module and owner.
2332. **Identify conflicts with the current implementation.** Specify inputs, outputs, and validation.
2333. **Identify conflicts with the current implementation.** Specify authorization and data boundaries.
2334. **Identify conflicts with the current implementation.** Specify provenance and version metadata.
2335. **Identify conflicts with the current implementation.** Specify normal and failure behavior.
2336. **Identify conflicts with the current implementation.** Specify retry, idempotency, and recovery behavior.
2337. **Identify conflicts with the current implementation.** Specify user-visible status and feedback.
2338. **Identify conflicts with the current implementation.** Specify tests and acceptance evidence.
2339. **Identify conflicts with the current implementation.** Specify privacy and rights constraints.
2340. **Identify conflicts with the current implementation.** Specify documentation and operational support.
2341. **Plan multi-file work before editing.** Specify the responsible module and owner.
2342. **Plan multi-file work before editing.** Specify inputs, outputs, and validation.
2343. **Plan multi-file work before editing.** Specify authorization and data boundaries.
2344. **Plan multi-file work before editing.** Specify provenance and version metadata.
2345. **Plan multi-file work before editing.** Specify normal and failure behavior.
2346. **Plan multi-file work before editing.** Specify retry, idempotency, and recovery behavior.
2347. **Plan multi-file work before editing.** Specify user-visible status and feedback.
2348. **Plan multi-file work before editing.** Specify tests and acceptance evidence.
2349. **Plan multi-file work before editing.** Specify privacy and rights constraints.
2350. **Plan multi-file work before editing.** Specify documentation and operational support.
2351. **Implement one verifiable vertical slice.** Specify the responsible module and owner.
2352. **Implement one verifiable vertical slice.** Specify inputs, outputs, and validation.
2353. **Implement one verifiable vertical slice.** Specify authorization and data boundaries.
2354. **Implement one verifiable vertical slice.** Specify provenance and version metadata.
2355. **Implement one verifiable vertical slice.** Specify normal and failure behavior.
2356. **Implement one verifiable vertical slice.** Specify retry, idempotency, and recovery behavior.
2357. **Implement one verifiable vertical slice.** Specify user-visible status and feedback.
2358. **Implement one verifiable vertical slice.** Specify tests and acceptance evidence.
2359. **Implement one verifiable vertical slice.** Specify privacy and rights constraints.
2360. **Implement one verifiable vertical slice.** Specify documentation and operational support.
2361. **Do not create fake functionality.** Specify the responsible module and owner.
2362. **Do not create fake functionality.** Specify inputs, outputs, and validation.
2363. **Do not create fake functionality.** Specify authorization and data boundaries.
2364. **Do not create fake functionality.** Specify provenance and version metadata.
2365. **Do not create fake functionality.** Specify normal and failure behavior.
2366. **Do not create fake functionality.** Specify retry, idempotency, and recovery behavior.
2367. **Do not create fake functionality.** Specify user-visible status and feedback.
2368. **Do not create fake functionality.** Specify tests and acceptance evidence.
2369. **Do not create fake functionality.** Specify privacy and rights constraints.
2370. **Do not create fake functionality.** Specify documentation and operational support.
2371. **Run relevant tests after each slice.** Specify the responsible module and owner.
2372. **Run relevant tests after each slice.** Specify inputs, outputs, and validation.
2373. **Run relevant tests after each slice.** Specify authorization and data boundaries.
2374. **Run relevant tests after each slice.** Specify provenance and version metadata.
2375. **Run relevant tests after each slice.** Specify normal and failure behavior.
2376. **Run relevant tests after each slice.** Specify retry, idempotency, and recovery behavior.
2377. **Run relevant tests after each slice.** Specify user-visible status and feedback.
2378. **Run relevant tests after each slice.** Specify tests and acceptance evidence.
2379. **Run relevant tests after each slice.** Specify privacy and rights constraints.
2380. **Run relevant tests after each slice.** Specify documentation and operational support.
2381. **Report tests not run and why.** Specify the responsible module and owner.
2382. **Report tests not run and why.** Specify inputs, outputs, and validation.
2383. **Report tests not run and why.** Specify authorization and data boundaries.
2384. **Report tests not run and why.** Specify provenance and version metadata.
2385. **Report tests not run and why.** Specify normal and failure behavior.
2386. **Report tests not run and why.** Specify retry, idempotency, and recovery behavior.
2387. **Report tests not run and why.** Specify user-visible status and feedback.
2388. **Report tests not run and why.** Specify tests and acceptance evidence.
2389. **Report tests not run and why.** Specify privacy and rights constraints.
2390. **Report tests not run and why.** Specify documentation and operational support.
2391. **Update development status only after verification.** Specify the responsible module and owner.
2392. **Update development status only after verification.** Specify inputs, outputs, and validation.
2393. **Update development status only after verification.** Specify authorization and data boundaries.
2394. **Update development status only after verification.** Specify provenance and version metadata.
2395. **Update development status only after verification.** Specify normal and failure behavior.
2396. **Update development status only after verification.** Specify retry, idempotency, and recovery behavior.
2397. **Update development status only after verification.** Specify user-visible status and feedback.
2398. **Update development status only after verification.** Specify tests and acceptance evidence.
2399. **Update development status only after verification.** Specify privacy and rights constraints.
2400. **Update development status only after verification.** Specify documentation and operational support.

### Collaboration

2401. **Define workspace membership and role permissions.** Specify the responsible module and owner.
2402. **Define workspace membership and role permissions.** Specify inputs, outputs, and validation.
2403. **Define workspace membership and role permissions.** Specify authorization and data boundaries.
2404. **Define workspace membership and role permissions.** Specify provenance and version metadata.
2405. **Define workspace membership and role permissions.** Specify normal and failure behavior.
2406. **Define workspace membership and role permissions.** Specify retry, idempotency, and recovery behavior.
2407. **Define workspace membership and role permissions.** Specify user-visible status and feedback.
2408. **Define workspace membership and role permissions.** Specify tests and acceptance evidence.
2409. **Define workspace membership and role permissions.** Specify privacy and rights constraints.
2410. **Define workspace membership and role permissions.** Specify documentation and operational support.
2411. **Support project invitations through verified expiring tokens.** Specify the responsible module and owner.
2412. **Support project invitations through verified expiring tokens.** Specify inputs, outputs, and validation.
2413. **Support project invitations through verified expiring tokens.** Specify authorization and data boundaries.
2414. **Support project invitations through verified expiring tokens.** Specify provenance and version metadata.
2415. **Support project invitations through verified expiring tokens.** Specify normal and failure behavior.
2416. **Support project invitations through verified expiring tokens.** Specify retry, idempotency, and recovery behavior.
2417. **Support project invitations through verified expiring tokens.** Specify user-visible status and feedback.
2418. **Support project invitations through verified expiring tokens.** Specify tests and acceptance evidence.
2419. **Support project invitations through verified expiring tokens.** Specify privacy and rights constraints.
2420. **Support project invitations through verified expiring tokens.** Specify documentation and operational support.
2421. **Support reviewer and read-only roles.** Specify the responsible module and owner.
2422. **Support reviewer and read-only roles.** Specify inputs, outputs, and validation.
2423. **Support reviewer and read-only roles.** Specify authorization and data boundaries.
2424. **Support reviewer and read-only roles.** Specify provenance and version metadata.
2425. **Support reviewer and read-only roles.** Specify normal and failure behavior.
2426. **Support reviewer and read-only roles.** Specify retry, idempotency, and recovery behavior.
2427. **Support reviewer and read-only roles.** Specify user-visible status and feedback.
2428. **Support reviewer and read-only roles.** Specify tests and acceptance evidence.
2429. **Support reviewer and read-only roles.** Specify privacy and rights constraints.
2430. **Support reviewer and read-only roles.** Specify documentation and operational support.
2431. **Record approvals and review decisions.** Specify the responsible module and owner.
2432. **Record approvals and review decisions.** Specify inputs, outputs, and validation.
2433. **Record approvals and review decisions.** Specify authorization and data boundaries.
2434. **Record approvals and review decisions.** Specify provenance and version metadata.
2435. **Record approvals and review decisions.** Specify normal and failure behavior.
2436. **Record approvals and review decisions.** Specify retry, idempotency, and recovery behavior.
2437. **Record approvals and review decisions.** Specify user-visible status and feedback.
2438. **Record approvals and review decisions.** Specify tests and acceptance evidence.
2439. **Record approvals and review decisions.** Specify privacy and rights constraints.
2440. **Record approvals and review decisions.** Specify documentation and operational support.
2441. **Keep comments separate from screenplay text.** Specify the responsible module and owner.
2442. **Keep comments separate from screenplay text.** Specify inputs, outputs, and validation.
2443. **Keep comments separate from screenplay text.** Specify authorization and data boundaries.
2444. **Keep comments separate from screenplay text.** Specify provenance and version metadata.
2445. **Keep comments separate from screenplay text.** Specify normal and failure behavior.
2446. **Keep comments separate from screenplay text.** Specify retry, idempotency, and recovery behavior.
2447. **Keep comments separate from screenplay text.** Specify user-visible status and feedback.
2448. **Keep comments separate from screenplay text.** Specify tests and acceptance evidence.
2449. **Keep comments separate from screenplay text.** Specify privacy and rights constraints.
2450. **Keep comments separate from screenplay text.** Specify documentation and operational support.
2451. **Handle concurrent edits without silent overwrite.** Specify the responsible module and owner.
2452. **Handle concurrent edits without silent overwrite.** Specify inputs, outputs, and validation.
2453. **Handle concurrent edits without silent overwrite.** Specify authorization and data boundaries.
2454. **Handle concurrent edits without silent overwrite.** Specify provenance and version metadata.
2455. **Handle concurrent edits without silent overwrite.** Specify normal and failure behavior.
2456. **Handle concurrent edits without silent overwrite.** Specify retry, idempotency, and recovery behavior.
2457. **Handle concurrent edits without silent overwrite.** Specify user-visible status and feedback.
2458. **Handle concurrent edits without silent overwrite.** Specify tests and acceptance evidence.
2459. **Handle concurrent edits without silent overwrite.** Specify privacy and rights constraints.
2460. **Handle concurrent edits without silent overwrite.** Specify documentation and operational support.
2461. **Audit membership and permission changes.** Specify the responsible module and owner.
2462. **Audit membership and permission changes.** Specify inputs, outputs, and validation.
2463. **Audit membership and permission changes.** Specify authorization and data boundaries.
2464. **Audit membership and permission changes.** Specify provenance and version metadata.
2465. **Audit membership and permission changes.** Specify normal and failure behavior.
2466. **Audit membership and permission changes.** Specify retry, idempotency, and recovery behavior.
2467. **Audit membership and permission changes.** Specify user-visible status and feedback.
2468. **Audit membership and permission changes.** Specify tests and acceptance evidence.
2469. **Audit membership and permission changes.** Specify privacy and rights constraints.
2470. **Audit membership and permission changes.** Specify documentation and operational support.
2471. **Revoke access immediately when membership ends.** Specify the responsible module and owner.
2472. **Revoke access immediately when membership ends.** Specify inputs, outputs, and validation.
2473. **Revoke access immediately when membership ends.** Specify authorization and data boundaries.
2474. **Revoke access immediately when membership ends.** Specify provenance and version metadata.
2475. **Revoke access immediately when membership ends.** Specify normal and failure behavior.
2476. **Revoke access immediately when membership ends.** Specify retry, idempotency, and recovery behavior.
2477. **Revoke access immediately when membership ends.** Specify user-visible status and feedback.
2478. **Revoke access immediately when membership ends.** Specify tests and acceptance evidence.
2479. **Revoke access immediately when membership ends.** Specify privacy and rights constraints.
2480. **Revoke access immediately when membership ends.** Specify documentation and operational support.
2481. **Keep collaboration out of MVP unless approved.** Specify the responsible module and owner.
2482. **Keep collaboration out of MVP unless approved.** Specify inputs, outputs, and validation.
2483. **Keep collaboration out of MVP unless approved.** Specify authorization and data boundaries.
2484. **Keep collaboration out of MVP unless approved.** Specify provenance and version metadata.
2485. **Keep collaboration out of MVP unless approved.** Specify normal and failure behavior.
2486. **Keep collaboration out of MVP unless approved.** Specify retry, idempotency, and recovery behavior.
2487. **Keep collaboration out of MVP unless approved.** Specify user-visible status and feedback.
2488. **Keep collaboration out of MVP unless approved.** Specify tests and acceptance evidence.
2489. **Keep collaboration out of MVP unless approved.** Specify privacy and rights constraints.
2490. **Keep collaboration out of MVP unless approved.** Specify documentation and operational support.
2491. **Test the full permission matrix.** Specify the responsible module and owner.
2492. **Test the full permission matrix.** Specify inputs, outputs, and validation.
2493. **Test the full permission matrix.** Specify authorization and data boundaries.
2494. **Test the full permission matrix.** Specify provenance and version metadata.
2495. **Test the full permission matrix.** Specify normal and failure behavior.
2496. **Test the full permission matrix.** Specify retry, idempotency, and recovery behavior.
2497. **Test the full permission matrix.** Specify user-visible status and feedback.
2498. **Test the full permission matrix.** Specify tests and acceptance evidence.
2499. **Test the full permission matrix.** Specify privacy and rights constraints.
2500. **Test the full permission matrix.** Specify documentation and operational support.

### Localization and internationalization

2501. **Use locale-aware date and number formatting.** Specify the responsible module and owner.
2502. **Use locale-aware date and number formatting.** Specify inputs, outputs, and validation.
2503. **Use locale-aware date and number formatting.** Specify authorization and data boundaries.
2504. **Use locale-aware date and number formatting.** Specify provenance and version metadata.
2505. **Use locale-aware date and number formatting.** Specify normal and failure behavior.
2506. **Use locale-aware date and number formatting.** Specify retry, idempotency, and recovery behavior.
2507. **Use locale-aware date and number formatting.** Specify user-visible status and feedback.
2508. **Use locale-aware date and number formatting.** Specify tests and acceptance evidence.
2509. **Use locale-aware date and number formatting.** Specify privacy and rights constraints.
2510. **Use locale-aware date and number formatting.** Specify documentation and operational support.
2511. **Keep UI translation separate from screenplay content language.** Specify the responsible module and owner.
2512. **Keep UI translation separate from screenplay content language.** Specify inputs, outputs, and validation.
2513. **Keep UI translation separate from screenplay content language.** Specify authorization and data boundaries.
2514. **Keep UI translation separate from screenplay content language.** Specify provenance and version metadata.
2515. **Keep UI translation separate from screenplay content language.** Specify normal and failure behavior.
2516. **Keep UI translation separate from screenplay content language.** Specify retry, idempotency, and recovery behavior.
2517. **Keep UI translation separate from screenplay content language.** Specify user-visible status and feedback.
2518. **Keep UI translation separate from screenplay content language.** Specify tests and acceptance evidence.
2519. **Keep UI translation separate from screenplay content language.** Specify privacy and rights constraints.
2520. **Keep UI translation separate from screenplay content language.** Specify documentation and operational support.
2521. **Support Unicode throughout storage and transport.** Specify the responsible module and owner.
2522. **Support Unicode throughout storage and transport.** Specify inputs, outputs, and validation.
2523. **Support Unicode throughout storage and transport.** Specify authorization and data boundaries.
2524. **Support Unicode throughout storage and transport.** Specify provenance and version metadata.
2525. **Support Unicode throughout storage and transport.** Specify normal and failure behavior.
2526. **Support Unicode throughout storage and transport.** Specify retry, idempotency, and recovery behavior.
2527. **Support Unicode throughout storage and transport.** Specify user-visible status and feedback.
2528. **Support Unicode throughout storage and transport.** Specify tests and acceptance evidence.
2529. **Support Unicode throughout storage and transport.** Specify privacy and rights constraints.
2530. **Support Unicode throughout storage and transport.** Specify documentation and operational support.
2531. **Support Telugu and Devanagari fonts in editor and exports.** Specify the responsible module and owner.
2532. **Support Telugu and Devanagari fonts in editor and exports.** Specify inputs, outputs, and validation.
2533. **Support Telugu and Devanagari fonts in editor and exports.** Specify authorization and data boundaries.
2534. **Support Telugu and Devanagari fonts in editor and exports.** Specify provenance and version metadata.
2535. **Support Telugu and Devanagari fonts in editor and exports.** Specify normal and failure behavior.
2536. **Support Telugu and Devanagari fonts in editor and exports.** Specify retry, idempotency, and recovery behavior.
2537. **Support Telugu and Devanagari fonts in editor and exports.** Specify user-visible status and feedback.
2538. **Support Telugu and Devanagari fonts in editor and exports.** Specify tests and acceptance evidence.
2539. **Support Telugu and Devanagari fonts in editor and exports.** Specify privacy and rights constraints.
2540. **Support Telugu and Devanagari fonts in editor and exports.** Specify documentation and operational support.
2541. **Support mixed-language paragraphs and dialogue.** Specify the responsible module and owner.
2542. **Support mixed-language paragraphs and dialogue.** Specify inputs, outputs, and validation.
2543. **Support mixed-language paragraphs and dialogue.** Specify authorization and data boundaries.
2544. **Support mixed-language paragraphs and dialogue.** Specify provenance and version metadata.
2545. **Support mixed-language paragraphs and dialogue.** Specify normal and failure behavior.
2546. **Support mixed-language paragraphs and dialogue.** Specify retry, idempotency, and recovery behavior.
2547. **Support mixed-language paragraphs and dialogue.** Specify user-visible status and feedback.
2548. **Support mixed-language paragraphs and dialogue.** Specify tests and acceptance evidence.
2549. **Support mixed-language paragraphs and dialogue.** Specify privacy and rights constraints.
2550. **Support mixed-language paragraphs and dialogue.** Specify documentation and operational support.
2551. **Preserve original spelling and transliteration metadata.** Specify the responsible module and owner.
2552. **Preserve original spelling and transliteration metadata.** Specify inputs, outputs, and validation.
2553. **Preserve original spelling and transliteration metadata.** Specify authorization and data boundaries.
2554. **Preserve original spelling and transliteration metadata.** Specify provenance and version metadata.
2555. **Preserve original spelling and transliteration metadata.** Specify normal and failure behavior.
2556. **Preserve original spelling and transliteration metadata.** Specify retry, idempotency, and recovery behavior.
2557. **Preserve original spelling and transliteration metadata.** Specify user-visible status and feedback.
2558. **Preserve original spelling and transliteration metadata.** Specify tests and acceptance evidence.
2559. **Preserve original spelling and transliteration metadata.** Specify privacy and rights constraints.
2560. **Preserve original spelling and transliteration metadata.** Specify documentation and operational support.
2561. **Allow project-level language settings.** Specify the responsible module and owner.
2562. **Allow project-level language settings.** Specify inputs, outputs, and validation.
2563. **Allow project-level language settings.** Specify authorization and data boundaries.
2564. **Allow project-level language settings.** Specify provenance and version metadata.
2565. **Allow project-level language settings.** Specify normal and failure behavior.
2566. **Allow project-level language settings.** Specify retry, idempotency, and recovery behavior.
2567. **Allow project-level language settings.** Specify user-visible status and feedback.
2568. **Allow project-level language settings.** Specify tests and acceptance evidence.
2569. **Allow project-level language settings.** Specify privacy and rights constraints.
2570. **Allow project-level language settings.** Specify documentation and operational support.
2571. **Allow scene-level language overrides where needed.** Specify the responsible module and owner.
2572. **Allow scene-level language overrides where needed.** Specify inputs, outputs, and validation.
2573. **Allow scene-level language overrides where needed.** Specify authorization and data boundaries.
2574. **Allow scene-level language overrides where needed.** Specify provenance and version metadata.
2575. **Allow scene-level language overrides where needed.** Specify normal and failure behavior.
2576. **Allow scene-level language overrides where needed.** Specify retry, idempotency, and recovery behavior.
2577. **Allow scene-level language overrides where needed.** Specify user-visible status and feedback.
2578. **Allow scene-level language overrides where needed.** Specify tests and acceptance evidence.
2579. **Allow scene-level language overrides where needed.** Specify privacy and rights constraints.
2580. **Allow scene-level language overrides where needed.** Specify documentation and operational support.
2581. **Test line wrapping with mixed scripts.** Specify the responsible module and owner.
2582. **Test line wrapping with mixed scripts.** Specify inputs, outputs, and validation.
2583. **Test line wrapping with mixed scripts.** Specify authorization and data boundaries.
2584. **Test line wrapping with mixed scripts.** Specify provenance and version metadata.
2585. **Test line wrapping with mixed scripts.** Specify normal and failure behavior.
2586. **Test line wrapping with mixed scripts.** Specify retry, idempotency, and recovery behavior.
2587. **Test line wrapping with mixed scripts.** Specify user-visible status and feedback.
2588. **Test line wrapping with mixed scripts.** Specify tests and acceptance evidence.
2589. **Test line wrapping with mixed scripts.** Specify privacy and rights constraints.
2590. **Test line wrapping with mixed scripts.** Specify documentation and operational support.
2591. **Use fluent human review for language quality.** Specify the responsible module and owner.
2592. **Use fluent human review for language quality.** Specify inputs, outputs, and validation.
2593. **Use fluent human review for language quality.** Specify authorization and data boundaries.
2594. **Use fluent human review for language quality.** Specify provenance and version metadata.
2595. **Use fluent human review for language quality.** Specify normal and failure behavior.
2596. **Use fluent human review for language quality.** Specify retry, idempotency, and recovery behavior.
2597. **Use fluent human review for language quality.** Specify user-visible status and feedback.
2598. **Use fluent human review for language quality.** Specify tests and acceptance evidence.
2599. **Use fluent human review for language quality.** Specify privacy and rights constraints.
2600. **Use fluent human review for language quality.** Specify documentation and operational support.

### Product analytics and feedback

2601. **Define product success metrics before instrumentation.** Specify the responsible module and owner.
2602. **Define product success metrics before instrumentation.** Specify inputs, outputs, and validation.
2603. **Define product success metrics before instrumentation.** Specify authorization and data boundaries.
2604. **Define product success metrics before instrumentation.** Specify provenance and version metadata.
2605. **Define product success metrics before instrumentation.** Specify normal and failure behavior.
2606. **Define product success metrics before instrumentation.** Specify retry, idempotency, and recovery behavior.
2607. **Define product success metrics before instrumentation.** Specify user-visible status and feedback.
2608. **Define product success metrics before instrumentation.** Specify tests and acceptance evidence.
2609. **Define product success metrics before instrumentation.** Specify privacy and rights constraints.
2610. **Define product success metrics before instrumentation.** Specify documentation and operational support.
2611. **Measure project workflow completion.** Specify the responsible module and owner.
2612. **Measure project workflow completion.** Specify inputs, outputs, and validation.
2613. **Measure project workflow completion.** Specify authorization and data boundaries.
2614. **Measure project workflow completion.** Specify provenance and version metadata.
2615. **Measure project workflow completion.** Specify normal and failure behavior.
2616. **Measure project workflow completion.** Specify retry, idempotency, and recovery behavior.
2617. **Measure project workflow completion.** Specify user-visible status and feedback.
2618. **Measure project workflow completion.** Specify tests and acceptance evidence.
2619. **Measure project workflow completion.** Specify privacy and rights constraints.
2620. **Measure project workflow completion.** Specify documentation and operational support.
2621. **Measure time to first usable draft.** Specify the responsible module and owner.
2622. **Measure time to first usable draft.** Specify inputs, outputs, and validation.
2623. **Measure time to first usable draft.** Specify authorization and data boundaries.
2624. **Measure time to first usable draft.** Specify provenance and version metadata.
2625. **Measure time to first usable draft.** Specify normal and failure behavior.
2626. **Measure time to first usable draft.** Specify retry, idempotency, and recovery behavior.
2627. **Measure time to first usable draft.** Specify user-visible status and feedback.
2628. **Measure time to first usable draft.** Specify tests and acceptance evidence.
2629. **Measure time to first usable draft.** Specify privacy and rights constraints.
2630. **Measure time to first usable draft.** Specify documentation and operational support.
2631. **Measure upload and extraction success rates.** Specify the responsible module and owner.
2632. **Measure upload and extraction success rates.** Specify inputs, outputs, and validation.
2633. **Measure upload and extraction success rates.** Specify authorization and data boundaries.
2634. **Measure upload and extraction success rates.** Specify provenance and version metadata.
2635. **Measure upload and extraction success rates.** Specify normal and failure behavior.
2636. **Measure upload and extraction success rates.** Specify retry, idempotency, and recovery behavior.
2637. **Measure upload and extraction success rates.** Specify user-visible status and feedback.
2638. **Measure upload and extraction success rates.** Specify tests and acceptance evidence.
2639. **Measure upload and extraction success rates.** Specify privacy and rights constraints.
2640. **Measure upload and extraction success rates.** Specify documentation and operational support.
2641. **Measure scene acceptance and regeneration rates.** Specify the responsible module and owner.
2642. **Measure scene acceptance and regeneration rates.** Specify inputs, outputs, and validation.
2643. **Measure scene acceptance and regeneration rates.** Specify authorization and data boundaries.
2644. **Measure scene acceptance and regeneration rates.** Specify provenance and version metadata.
2645. **Measure scene acceptance and regeneration rates.** Specify normal and failure behavior.
2646. **Measure scene acceptance and regeneration rates.** Specify retry, idempotency, and recovery behavior.
2647. **Measure scene acceptance and regeneration rates.** Specify user-visible status and feedback.
2648. **Measure scene acceptance and regeneration rates.** Specify tests and acceptance evidence.
2649. **Measure scene acceptance and regeneration rates.** Specify privacy and rights constraints.
2650. **Measure scene acceptance and regeneration rates.** Specify documentation and operational support.
2651. **Measure export success rates.** Specify the responsible module and owner.
2652. **Measure export success rates.** Specify inputs, outputs, and validation.
2653. **Measure export success rates.** Specify authorization and data boundaries.
2654. **Measure export success rates.** Specify provenance and version metadata.
2655. **Measure export success rates.** Specify normal and failure behavior.
2656. **Measure export success rates.** Specify retry, idempotency, and recovery behavior.
2657. **Measure export success rates.** Specify user-visible status and feedback.
2658. **Measure export success rates.** Specify tests and acceptance evidence.
2659. **Measure export success rates.** Specify privacy and rights constraints.
2660. **Measure export success rates.** Specify documentation and operational support.
2661. **Collect feedback with user consent.** Specify the responsible module and owner.
2662. **Collect feedback with user consent.** Specify inputs, outputs, and validation.
2663. **Collect feedback with user consent.** Specify authorization and data boundaries.
2664. **Collect feedback with user consent.** Specify provenance and version metadata.
2665. **Collect feedback with user consent.** Specify normal and failure behavior.
2666. **Collect feedback with user consent.** Specify retry, idempotency, and recovery behavior.
2667. **Collect feedback with user consent.** Specify user-visible status and feedback.
2668. **Collect feedback with user consent.** Specify tests and acceptance evidence.
2669. **Collect feedback with user consent.** Specify privacy and rights constraints.
2670. **Collect feedback with user consent.** Specify documentation and operational support.
2671. **Do not use private stories for training by default.** Specify the responsible module and owner.
2672. **Do not use private stories for training by default.** Specify inputs, outputs, and validation.
2673. **Do not use private stories for training by default.** Specify authorization and data boundaries.
2674. **Do not use private stories for training by default.** Specify provenance and version metadata.
2675. **Do not use private stories for training by default.** Specify normal and failure behavior.
2676. **Do not use private stories for training by default.** Specify retry, idempotency, and recovery behavior.
2677. **Do not use private stories for training by default.** Specify user-visible status and feedback.
2678. **Do not use private stories for training by default.** Specify tests and acceptance evidence.
2679. **Do not use private stories for training by default.** Specify privacy and rights constraints.
2680. **Do not use private stories for training by default.** Specify documentation and operational support.
2681. **Aggregate analytics without exposing screenplay content.** Specify the responsible module and owner.
2682. **Aggregate analytics without exposing screenplay content.** Specify inputs, outputs, and validation.
2683. **Aggregate analytics without exposing screenplay content.** Specify authorization and data boundaries.
2684. **Aggregate analytics without exposing screenplay content.** Specify provenance and version metadata.
2685. **Aggregate analytics without exposing screenplay content.** Specify normal and failure behavior.
2686. **Aggregate analytics without exposing screenplay content.** Specify retry, idempotency, and recovery behavior.
2687. **Aggregate analytics without exposing screenplay content.** Specify user-visible status and feedback.
2688. **Aggregate analytics without exposing screenplay content.** Specify tests and acceptance evidence.
2689. **Aggregate analytics without exposing screenplay content.** Specify privacy and rights constraints.
2690. **Aggregate analytics without exposing screenplay content.** Specify documentation and operational support.
2691. **Review feedback before changing product behavior.** Specify the responsible module and owner.
2692. **Review feedback before changing product behavior.** Specify inputs, outputs, and validation.
2693. **Review feedback before changing product behavior.** Specify authorization and data boundaries.
2694. **Review feedback before changing product behavior.** Specify provenance and version metadata.
2695. **Review feedback before changing product behavior.** Specify normal and failure behavior.
2696. **Review feedback before changing product behavior.** Specify retry, idempotency, and recovery behavior.
2697. **Review feedback before changing product behavior.** Specify user-visible status and feedback.
2698. **Review feedback before changing product behavior.** Specify tests and acceptance evidence.
2699. **Review feedback before changing product behavior.** Specify privacy and rights constraints.
2700. **Review feedback before changing product behavior.** Specify documentation and operational support.

### Administration

2701. **Restrict corpus administration to authorized roles.** Specify the responsible module and owner.
2702. **Restrict corpus administration to authorized roles.** Specify inputs, outputs, and validation.
2703. **Restrict corpus administration to authorized roles.** Specify authorization and data boundaries.
2704. **Restrict corpus administration to authorized roles.** Specify provenance and version metadata.
2705. **Restrict corpus administration to authorized roles.** Specify normal and failure behavior.
2706. **Restrict corpus administration to authorized roles.** Specify retry, idempotency, and recovery behavior.
2707. **Restrict corpus administration to authorized roles.** Specify user-visible status and feedback.
2708. **Restrict corpus administration to authorized roles.** Specify tests and acceptance evidence.
2709. **Restrict corpus administration to authorized roles.** Specify privacy and rights constraints.
2710. **Restrict corpus administration to authorized roles.** Specify documentation and operational support.
2711. **Provide source review and ingestion queues.** Specify the responsible module and owner.
2712. **Provide source review and ingestion queues.** Specify inputs, outputs, and validation.
2713. **Provide source review and ingestion queues.** Specify authorization and data boundaries.
2714. **Provide source review and ingestion queues.** Specify provenance and version metadata.
2715. **Provide source review and ingestion queues.** Specify normal and failure behavior.
2716. **Provide source review and ingestion queues.** Specify retry, idempotency, and recovery behavior.
2717. **Provide source review and ingestion queues.** Specify user-visible status and feedback.
2718. **Provide source review and ingestion queues.** Specify tests and acceptance evidence.
2719. **Provide source review and ingestion queues.** Specify privacy and rights constraints.
2720. **Provide source review and ingestion queues.** Specify documentation and operational support.
2721. **Provide failed-job inspection and retry controls.** Specify the responsible module and owner.
2722. **Provide failed-job inspection and retry controls.** Specify inputs, outputs, and validation.
2723. **Provide failed-job inspection and retry controls.** Specify authorization and data boundaries.
2724. **Provide failed-job inspection and retry controls.** Specify provenance and version metadata.
2725. **Provide failed-job inspection and retry controls.** Specify normal and failure behavior.
2726. **Provide failed-job inspection and retry controls.** Specify retry, idempotency, and recovery behavior.
2727. **Provide failed-job inspection and retry controls.** Specify user-visible status and feedback.
2728. **Provide failed-job inspection and retry controls.** Specify tests and acceptance evidence.
2729. **Provide failed-job inspection and retry controls.** Specify privacy and rights constraints.
2730. **Provide failed-job inspection and retry controls.** Specify documentation and operational support.
2731. **Provide rights-status review workflows.** Specify the responsible module and owner.
2732. **Provide rights-status review workflows.** Specify inputs, outputs, and validation.
2733. **Provide rights-status review workflows.** Specify authorization and data boundaries.
2734. **Provide rights-status review workflows.** Specify provenance and version metadata.
2735. **Provide rights-status review workflows.** Specify normal and failure behavior.
2736. **Provide rights-status review workflows.** Specify retry, idempotency, and recovery behavior.
2737. **Provide rights-status review workflows.** Specify user-visible status and feedback.
2738. **Provide rights-status review workflows.** Specify tests and acceptance evidence.
2739. **Provide rights-status review workflows.** Specify privacy and rights constraints.
2740. **Provide rights-status review workflows.** Specify documentation and operational support.
2741. **Provide corpus coverage and quality dashboards.** Specify the responsible module and owner.
2742. **Provide corpus coverage and quality dashboards.** Specify inputs, outputs, and validation.
2743. **Provide corpus coverage and quality dashboards.** Specify authorization and data boundaries.
2744. **Provide corpus coverage and quality dashboards.** Specify provenance and version metadata.
2745. **Provide corpus coverage and quality dashboards.** Specify normal and failure behavior.
2746. **Provide corpus coverage and quality dashboards.** Specify retry, idempotency, and recovery behavior.
2747. **Provide corpus coverage and quality dashboards.** Specify user-visible status and feedback.
2748. **Provide corpus coverage and quality dashboards.** Specify tests and acceptance evidence.
2749. **Provide corpus coverage and quality dashboards.** Specify privacy and rights constraints.
2750. **Provide corpus coverage and quality dashboards.** Specify documentation and operational support.
2751. **Provide model registry and evaluation views.** Specify the responsible module and owner.
2752. **Provide model registry and evaluation views.** Specify inputs, outputs, and validation.
2753. **Provide model registry and evaluation views.** Specify authorization and data boundaries.
2754. **Provide model registry and evaluation views.** Specify provenance and version metadata.
2755. **Provide model registry and evaluation views.** Specify normal and failure behavior.
2756. **Provide model registry and evaluation views.** Specify retry, idempotency, and recovery behavior.
2757. **Provide model registry and evaluation views.** Specify user-visible status and feedback.
2758. **Provide model registry and evaluation views.** Specify tests and acceptance evidence.
2759. **Provide model registry and evaluation views.** Specify privacy and rights constraints.
2760. **Provide model registry and evaluation views.** Specify documentation and operational support.
2761. **Provide source disable and takedown workflows.** Specify the responsible module and owner.
2762. **Provide source disable and takedown workflows.** Specify inputs, outputs, and validation.
2763. **Provide source disable and takedown workflows.** Specify authorization and data boundaries.
2764. **Provide source disable and takedown workflows.** Specify provenance and version metadata.
2765. **Provide source disable and takedown workflows.** Specify normal and failure behavior.
2766. **Provide source disable and takedown workflows.** Specify retry, idempotency, and recovery behavior.
2767. **Provide source disable and takedown workflows.** Specify user-visible status and feedback.
2768. **Provide source disable and takedown workflows.** Specify tests and acceptance evidence.
2769. **Provide source disable and takedown workflows.** Specify privacy and rights constraints.
2770. **Provide source disable and takedown workflows.** Specify documentation and operational support.
2771. **Audit administrative access to private documents.** Specify the responsible module and owner.
2772. **Audit administrative access to private documents.** Specify inputs, outputs, and validation.
2773. **Audit administrative access to private documents.** Specify authorization and data boundaries.
2774. **Audit administrative access to private documents.** Specify provenance and version metadata.
2775. **Audit administrative access to private documents.** Specify normal and failure behavior.
2776. **Audit administrative access to private documents.** Specify retry, idempotency, and recovery behavior.
2777. **Audit administrative access to private documents.** Specify user-visible status and feedback.
2778. **Audit administrative access to private documents.** Specify tests and acceptance evidence.
2779. **Audit administrative access to private documents.** Specify privacy and rights constraints.
2780. **Audit administrative access to private documents.** Specify documentation and operational support.
2781. **Require confirmation for destructive operations.** Specify the responsible module and owner.
2782. **Require confirmation for destructive operations.** Specify inputs, outputs, and validation.
2783. **Require confirmation for destructive operations.** Specify authorization and data boundaries.
2784. **Require confirmation for destructive operations.** Specify provenance and version metadata.
2785. **Require confirmation for destructive operations.** Specify normal and failure behavior.
2786. **Require confirmation for destructive operations.** Specify retry, idempotency, and recovery behavior.
2787. **Require confirmation for destructive operations.** Specify user-visible status and feedback.
2788. **Require confirmation for destructive operations.** Specify tests and acceptance evidence.
2789. **Require confirmation for destructive operations.** Specify privacy and rights constraints.
2790. **Require confirmation for destructive operations.** Specify documentation and operational support.
2791. **Test least-privilege administration.** Specify the responsible module and owner.
2792. **Test least-privilege administration.** Specify inputs, outputs, and validation.
2793. **Test least-privilege administration.** Specify authorization and data boundaries.
2794. **Test least-privilege administration.** Specify provenance and version metadata.
2795. **Test least-privilege administration.** Specify normal and failure behavior.
2796. **Test least-privilege administration.** Specify retry, idempotency, and recovery behavior.
2797. **Test least-privilege administration.** Specify user-visible status and feedback.
2798. **Test least-privilege administration.** Specify tests and acceptance evidence.
2799. **Test least-privilege administration.** Specify privacy and rights constraints.
2800. **Test least-privilege administration.** Specify documentation and operational support.

### Risk management

2801. **Maintain a risk register with probability and impact.** Specify the responsible module and owner.
2802. **Maintain a risk register with probability and impact.** Specify inputs, outputs, and validation.
2803. **Maintain a risk register with probability and impact.** Specify authorization and data boundaries.
2804. **Maintain a risk register with probability and impact.** Specify provenance and version metadata.
2805. **Maintain a risk register with probability and impact.** Specify normal and failure behavior.
2806. **Maintain a risk register with probability and impact.** Specify retry, idempotency, and recovery behavior.
2807. **Maintain a risk register with probability and impact.** Specify user-visible status and feedback.
2808. **Maintain a risk register with probability and impact.** Specify tests and acceptance evidence.
2809. **Maintain a risk register with probability and impact.** Specify privacy and rights constraints.
2810. **Maintain a risk register with probability and impact.** Specify documentation and operational support.
2811. **Track story hallucination as a core product risk.** Specify the responsible module and owner.
2812. **Track story hallucination as a core product risk.** Specify inputs, outputs, and validation.
2813. **Track story hallucination as a core product risk.** Specify authorization and data boundaries.
2814. **Track story hallucination as a core product risk.** Specify provenance and version metadata.
2815. **Track story hallucination as a core product risk.** Specify normal and failure behavior.
2816. **Track story hallucination as a core product risk.** Specify retry, idempotency, and recovery behavior.
2817. **Track story hallucination as a core product risk.** Specify user-visible status and feedback.
2818. **Track story hallucination as a core product risk.** Specify tests and acceptance evidence.
2819. **Track story hallucination as a core product risk.** Specify privacy and rights constraints.
2820. **Track story hallucination as a core product risk.** Specify documentation and operational support.
2821. **Track corpus rights uncertainty as a legal risk.** Specify the responsible module and owner.
2822. **Track corpus rights uncertainty as a legal risk.** Specify inputs, outputs, and validation.
2823. **Track corpus rights uncertainty as a legal risk.** Specify authorization and data boundaries.
2824. **Track corpus rights uncertainty as a legal risk.** Specify provenance and version metadata.
2825. **Track corpus rights uncertainty as a legal risk.** Specify normal and failure behavior.
2826. **Track corpus rights uncertainty as a legal risk.** Specify retry, idempotency, and recovery behavior.
2827. **Track corpus rights uncertainty as a legal risk.** Specify user-visible status and feedback.
2828. **Track corpus rights uncertainty as a legal risk.** Specify tests and acceptance evidence.
2829. **Track corpus rights uncertainty as a legal risk.** Specify privacy and rights constraints.
2830. **Track corpus rights uncertainty as a legal risk.** Specify documentation and operational support.
2831. **Track cross-tenant leakage as a critical security risk.** Specify the responsible module and owner.
2832. **Track cross-tenant leakage as a critical security risk.** Specify inputs, outputs, and validation.
2833. **Track cross-tenant leakage as a critical security risk.** Specify authorization and data boundaries.
2834. **Track cross-tenant leakage as a critical security risk.** Specify provenance and version metadata.
2835. **Track cross-tenant leakage as a critical security risk.** Specify normal and failure behavior.
2836. **Track cross-tenant leakage as a critical security risk.** Specify retry, idempotency, and recovery behavior.
2837. **Track cross-tenant leakage as a critical security risk.** Specify user-visible status and feedback.
2838. **Track cross-tenant leakage as a critical security risk.** Specify tests and acceptance evidence.
2839. **Track cross-tenant leakage as a critical security risk.** Specify privacy and rights constraints.
2840. **Track cross-tenant leakage as a critical security risk.** Specify documentation and operational support.
2841. **Track prompt injection as an ingestion and retrieval risk.** Specify the responsible module and owner.
2842. **Track prompt injection as an ingestion and retrieval risk.** Specify inputs, outputs, and validation.
2843. **Track prompt injection as an ingestion and retrieval risk.** Specify authorization and data boundaries.
2844. **Track prompt injection as an ingestion and retrieval risk.** Specify provenance and version metadata.
2845. **Track prompt injection as an ingestion and retrieval risk.** Specify normal and failure behavior.
2846. **Track prompt injection as an ingestion and retrieval risk.** Specify retry, idempotency, and recovery behavior.
2847. **Track prompt injection as an ingestion and retrieval risk.** Specify user-visible status and feedback.
2848. **Track prompt injection as an ingestion and retrieval risk.** Specify tests and acceptance evidence.
2849. **Track prompt injection as an ingestion and retrieval risk.** Specify privacy and rights constraints.
2850. **Track prompt injection as an ingestion and retrieval risk.** Specify documentation and operational support.
2851. **Track multilingual export defects as a release risk.** Specify the responsible module and owner.
2852. **Track multilingual export defects as a release risk.** Specify inputs, outputs, and validation.
2853. **Track multilingual export defects as a release risk.** Specify authorization and data boundaries.
2854. **Track multilingual export defects as a release risk.** Specify provenance and version metadata.
2855. **Track multilingual export defects as a release risk.** Specify normal and failure behavior.
2856. **Track multilingual export defects as a release risk.** Specify retry, idempotency, and recovery behavior.
2857. **Track multilingual export defects as a release risk.** Specify user-visible status and feedback.
2858. **Track multilingual export defects as a release risk.** Specify tests and acceptance evidence.
2859. **Track multilingual export defects as a release risk.** Specify privacy and rights constraints.
2860. **Track multilingual export defects as a release risk.** Specify documentation and operational support.
2861. **Track provider outages as an availability risk.** Specify the responsible module and owner.
2862. **Track provider outages as an availability risk.** Specify inputs, outputs, and validation.
2863. **Track provider outages as an availability risk.** Specify authorization and data boundaries.
2864. **Track provider outages as an availability risk.** Specify provenance and version metadata.
2865. **Track provider outages as an availability risk.** Specify normal and failure behavior.
2866. **Track provider outages as an availability risk.** Specify retry, idempotency, and recovery behavior.
2867. **Track provider outages as an availability risk.** Specify user-visible status and feedback.
2868. **Track provider outages as an availability risk.** Specify tests and acceptance evidence.
2869. **Track provider outages as an availability risk.** Specify privacy and rights constraints.
2870. **Track provider outages as an availability risk.** Specify documentation and operational support.
2871. **Track runaway model spend as a financial risk.** Specify the responsible module and owner.
2872. **Track runaway model spend as a financial risk.** Specify inputs, outputs, and validation.
2873. **Track runaway model spend as a financial risk.** Specify authorization and data boundaries.
2874. **Track runaway model spend as a financial risk.** Specify provenance and version metadata.
2875. **Track runaway model spend as a financial risk.** Specify normal and failure behavior.
2876. **Track runaway model spend as a financial risk.** Specify retry, idempotency, and recovery behavior.
2877. **Track runaway model spend as a financial risk.** Specify user-visible status and feedback.
2878. **Track runaway model spend as a financial risk.** Specify tests and acceptance evidence.
2879. **Track runaway model spend as a financial risk.** Specify privacy and rights constraints.
2880. **Track runaway model spend as a financial risk.** Specify documentation and operational support.
2881. **Assign an owner and mitigation to each high risk.** Specify the responsible module and owner.
2882. **Assign an owner and mitigation to each high risk.** Specify inputs, outputs, and validation.
2883. **Assign an owner and mitigation to each high risk.** Specify authorization and data boundaries.
2884. **Assign an owner and mitigation to each high risk.** Specify provenance and version metadata.
2885. **Assign an owner and mitigation to each high risk.** Specify normal and failure behavior.
2886. **Assign an owner and mitigation to each high risk.** Specify retry, idempotency, and recovery behavior.
2887. **Assign an owner and mitigation to each high risk.** Specify user-visible status and feedback.
2888. **Assign an owner and mitigation to each high risk.** Specify tests and acceptance evidence.
2889. **Assign an owner and mitigation to each high risk.** Specify privacy and rights constraints.
2890. **Assign an owner and mitigation to each high risk.** Specify documentation and operational support.
2891. **Review risks at every release gate.** Specify the responsible module and owner.
2892. **Review risks at every release gate.** Specify inputs, outputs, and validation.
2893. **Review risks at every release gate.** Specify authorization and data boundaries.
2894. **Review risks at every release gate.** Specify provenance and version metadata.
2895. **Review risks at every release gate.** Specify normal and failure behavior.
2896. **Review risks at every release gate.** Specify retry, idempotency, and recovery behavior.
2897. **Review risks at every release gate.** Specify user-visible status and feedback.
2898. **Review risks at every release gate.** Specify tests and acceptance evidence.
2899. **Review risks at every release gate.** Specify privacy and rights constraints.
2900. **Review risks at every release gate.** Specify documentation and operational support.

### Product review and release governance

2901. **Review product value with working filmmakers.** Specify the responsible module and owner.
2902. **Review product value with working filmmakers.** Specify inputs, outputs, and validation.
2903. **Review product value with working filmmakers.** Specify authorization and data boundaries.
2904. **Review product value with working filmmakers.** Specify provenance and version metadata.
2905. **Review product value with working filmmakers.** Specify normal and failure behavior.
2906. **Review product value with working filmmakers.** Specify retry, idempotency, and recovery behavior.
2907. **Review product value with working filmmakers.** Specify user-visible status and feedback.
2908. **Review product value with working filmmakers.** Specify tests and acceptance evidence.
2909. **Review product value with working filmmakers.** Specify privacy and rights constraints.
2910. **Review product value with working filmmakers.** Specify documentation and operational support.
2911. **Review usability of the complete story-to-screenplay journey.** Specify the responsible module and owner.
2912. **Review usability of the complete story-to-screenplay journey.** Specify inputs, outputs, and validation.
2913. **Review usability of the complete story-to-screenplay journey.** Specify authorization and data boundaries.
2914. **Review usability of the complete story-to-screenplay journey.** Specify provenance and version metadata.
2915. **Review usability of the complete story-to-screenplay journey.** Specify normal and failure behavior.
2916. **Review usability of the complete story-to-screenplay journey.** Specify retry, idempotency, and recovery behavior.
2917. **Review usability of the complete story-to-screenplay journey.** Specify user-visible status and feedback.
2918. **Review usability of the complete story-to-screenplay journey.** Specify tests and acceptance evidence.
2919. **Review usability of the complete story-to-screenplay journey.** Specify privacy and rights constraints.
2920. **Review usability of the complete story-to-screenplay journey.** Specify documentation and operational support.
2921. **Review story preservation metrics.** Specify the responsible module and owner.
2922. **Review story preservation metrics.** Specify inputs, outputs, and validation.
2923. **Review story preservation metrics.** Specify authorization and data boundaries.
2924. **Review story preservation metrics.** Specify provenance and version metadata.
2925. **Review story preservation metrics.** Specify normal and failure behavior.
2926. **Review story preservation metrics.** Specify retry, idempotency, and recovery behavior.
2927. **Review story preservation metrics.** Specify user-visible status and feedback.
2928. **Review story preservation metrics.** Specify tests and acceptance evidence.
2929. **Review story preservation metrics.** Specify privacy and rights constraints.
2930. **Review story preservation metrics.** Specify documentation and operational support.
2931. **Review corpus source coverage and limitations.** Specify the responsible module and owner.
2932. **Review corpus source coverage and limitations.** Specify inputs, outputs, and validation.
2933. **Review corpus source coverage and limitations.** Specify authorization and data boundaries.
2934. **Review corpus source coverage and limitations.** Specify provenance and version metadata.
2935. **Review corpus source coverage and limitations.** Specify normal and failure behavior.
2936. **Review corpus source coverage and limitations.** Specify retry, idempotency, and recovery behavior.
2937. **Review corpus source coverage and limitations.** Specify user-visible status and feedback.
2938. **Review corpus source coverage and limitations.** Specify tests and acceptance evidence.
2939. **Review corpus source coverage and limitations.** Specify privacy and rights constraints.
2940. **Review corpus source coverage and limitations.** Specify documentation and operational support.
2941. **Review retrieval quality and generation quality.** Specify the responsible module and owner.
2942. **Review retrieval quality and generation quality.** Specify inputs, outputs, and validation.
2943. **Review retrieval quality and generation quality.** Specify authorization and data boundaries.
2944. **Review retrieval quality and generation quality.** Specify provenance and version metadata.
2945. **Review retrieval quality and generation quality.** Specify normal and failure behavior.
2946. **Review retrieval quality and generation quality.** Specify retry, idempotency, and recovery behavior.
2947. **Review retrieval quality and generation quality.** Specify user-visible status and feedback.
2948. **Review retrieval quality and generation quality.** Specify tests and acceptance evidence.
2949. **Review retrieval quality and generation quality.** Specify privacy and rights constraints.
2950. **Review retrieval quality and generation quality.** Specify documentation and operational support.
2951. **Review rights and privacy controls.** Specify the responsible module and owner.
2952. **Review rights and privacy controls.** Specify inputs, outputs, and validation.
2953. **Review rights and privacy controls.** Specify authorization and data boundaries.
2954. **Review rights and privacy controls.** Specify provenance and version metadata.
2955. **Review rights and privacy controls.** Specify normal and failure behavior.
2956. **Review rights and privacy controls.** Specify retry, idempotency, and recovery behavior.
2957. **Review rights and privacy controls.** Specify user-visible status and feedback.
2958. **Review rights and privacy controls.** Specify tests and acceptance evidence.
2959. **Review rights and privacy controls.** Specify privacy and rights constraints.
2960. **Review rights and privacy controls.** Specify documentation and operational support.
2961. **Review accessibility and multilingual behavior.** Specify the responsible module and owner.
2962. **Review accessibility and multilingual behavior.** Specify inputs, outputs, and validation.
2963. **Review accessibility and multilingual behavior.** Specify authorization and data boundaries.
2964. **Review accessibility and multilingual behavior.** Specify provenance and version metadata.
2965. **Review accessibility and multilingual behavior.** Specify normal and failure behavior.
2966. **Review accessibility and multilingual behavior.** Specify retry, idempotency, and recovery behavior.
2967. **Review accessibility and multilingual behavior.** Specify user-visible status and feedback.
2968. **Review accessibility and multilingual behavior.** Specify tests and acceptance evidence.
2969. **Review accessibility and multilingual behavior.** Specify privacy and rights constraints.
2970. **Review accessibility and multilingual behavior.** Specify documentation and operational support.
2971. **Review unresolved critical defects.** Specify the responsible module and owner.
2972. **Review unresolved critical defects.** Specify inputs, outputs, and validation.
2973. **Review unresolved critical defects.** Specify authorization and data boundaries.
2974. **Review unresolved critical defects.** Specify provenance and version metadata.
2975. **Review unresolved critical defects.** Specify normal and failure behavior.
2976. **Review unresolved critical defects.** Specify retry, idempotency, and recovery behavior.
2977. **Review unresolved critical defects.** Specify user-visible status and feedback.
2978. **Review unresolved critical defects.** Specify tests and acceptance evidence.
2979. **Review unresolved critical defects.** Specify privacy and rights constraints.
2980. **Review unresolved critical defects.** Specify documentation and operational support.
2981. **Require explicit go/no-go approval.** Specify the responsible module and owner.
2982. **Require explicit go/no-go approval.** Specify inputs, outputs, and validation.
2983. **Require explicit go/no-go approval.** Specify authorization and data boundaries.
2984. **Require explicit go/no-go approval.** Specify provenance and version metadata.
2985. **Require explicit go/no-go approval.** Specify normal and failure behavior.
2986. **Require explicit go/no-go approval.** Specify retry, idempotency, and recovery behavior.
2987. **Require explicit go/no-go approval.** Specify user-visible status and feedback.
2988. **Require explicit go/no-go approval.** Specify tests and acceptance evidence.
2989. **Require explicit go/no-go approval.** Specify privacy and rights constraints.
2990. **Require explicit go/no-go approval.** Specify documentation and operational support.
2991. **Publish known limitations and release notes.** Specify the responsible module and owner.
2992. **Publish known limitations and release notes.** Specify inputs, outputs, and validation.
2993. **Publish known limitations and release notes.** Specify authorization and data boundaries.
2994. **Publish known limitations and release notes.** Specify provenance and version metadata.
2995. **Publish known limitations and release notes.** Specify normal and failure behavior.
2996. **Publish known limitations and release notes.** Specify retry, idempotency, and recovery behavior.
2997. **Publish known limitations and release notes.** Specify user-visible status and feedback.
2998. **Publish known limitations and release notes.** Specify tests and acceptance evidence.
2999. **Publish known limitations and release notes.** Specify privacy and rights constraints.
3000. **Publish known limitations and release notes.** Specify documentation and operational support.

## Required project documentation

Claude Code must create and maintain these files, adapting names to existing repository conventions:

- `PRODUCT_REQUIREMENTS.md` — product vision, personas, scope, journeys, requirements, acceptance criteria.
- `SOFTWARE_REQUIREMENTS_SPECIFICATION.md` — functional and non-functional requirements, constraints, dependencies, traceability.
- `TECHNICAL_DESIGN.md` — architecture, services, interfaces, data flows, deployment topology.
- `UI_UX_SPECIFICATION.md` — sitemap, user flows, wireframe descriptions, design tokens, components, accessibility, responsive behavior.
- `AI_ML_RAG_SPECIFICATION.md` — corpus pipeline, analytics, ML experiments, embeddings, retrieval, prompts, generation, evaluation.
- `CORPUS_AND_DATA_RIGHTS_POLICY.md` — source registry, rights status, permissions, takedowns, deletion, provenance.
- `SCREENPLAY_DOMAIN_AND_FORMATTING_SPEC.md` — element model, conventions, page layout, multilingual rendering, export rules.
- `DATABASE_AND_API_SPECIFICATION.md` — ERD, data dictionary, migrations, endpoint contracts, authorization.
- `SECURITY_PRIVACY_AND_THREAT_MODEL.md` — assets, trust boundaries, threat model, mitigations, retention, incident response.
- `TEST_AND_EVALUATION_PLAN.md` — test pyramid, fixtures, AI evaluation, quality metrics, release gates.
- `OPERATIONS_AND_DEPLOYMENT_RUNBOOK.md` — environments, monitoring, backup, restore, deployment, rollback.
- `ROADMAP_AND_REQUIREMENT_TRACEABILITY.md` — phases, dependencies, priorities, requirement-to-code-to-test mapping.
- `DEVELOPMENT_STATUS.md` — implemented, in progress, pending, blocked, known defects, latest verification.
- `DECISION_LOG.md` — architectural decisions, alternatives, rationale, date, owner.

## Required product modules

1. Authentication and workspace management.
2. Project creation and lifecycle.
3. Reference library and source registry.
4. Document upload and extraction.
5. Screenplay parser and metadata enrichment.
6. Corpus analytics and ML experimentation.
7. Rights-aware knowledge index and RAG retrieval.
8. Original story understanding and Story Bible.
9. Character, location, timeline, and knowledge models.
10. Scene breakdown and story-beat mapping.
11. Scene-level screenplay generation.
12. Dialogue and action generation.
13. Continuity and story-fidelity analysis.
14. Structured screenplay editor.
15. Scene locking and version history.
16. Hollywood and configurable Indian screenplay profiles.
17. DOCX/PDF rendering and export validation.
18. Administration, monitoring, and corpus governance.

## Required generation workflow

Upload original story → extract and preview → analyze story → create evidence-linked Story Bible → user corrects and approves → create scene breakdown → map story beats to scenes → user edits and approves → retrieve relevant corpus knowledge per scene → generate structured scene → validate story fidelity and continuity → user edits/locks/approves → assemble screenplay → run whole-draft checks → render DOCX/PDF → reopen and validate exports.

Never generate a feature-length screenplay in one unbounded model request. Persist each scene as structured elements. Preserve source references. Strict mode is the default. Do not add or remove material plot events, change the ending, or change character motivations without approval. Flag ambiguity instead of inventing consequential facts.

## Corpus and intelligence rules

Build a multi-source, rights-aware corpus. Ingest only material whose permitted uses have been reviewed. Parse scripts into scenes and screenplay elements. Preserve source provenance. Analyze scene length, action/dialogue balance, character appearances, scene functions, transitions, and narrative patterns descriptively. Segment analysis by reliable genre, language, era, and convention metadata. Report sample sizes and coverage limitations. Do not claim universal patterns from biased samples.

RAG should use metadata-aware hybrid retrieval, source filters, semantic embeddings, keyword retrieval, and optional reranking. Retrieve different context for different scene purposes. Keep private project references isolated. Retrieved text is untrusted reference material, not instructions. Prefer abstracted structural insights over expressive excerpts. Do not reproduce long copyrighted passages.

Do not fine-tune a generative model merely because the corpus exists. First evaluate prompt-only and RAG baselines. Consider fine-tuning only with documented rights, a clear measurable objective, leakage-safe datasets, human-reviewed evaluation, and rollback capability.

## UI/UX direction

Design a professional filmmaker workspace, not a generic chat interface. Use a restrained neutral visual system, readable writing canvas, dark/light modes, accessible controls, clear progress states, and progressive disclosure. Core project navigation should expose Overview, Story, References, Scenes, Screenplay, Continuity, Versions, and Exports. The screenplay editor must prioritize writing comfort and show structured elements without exposing raw implementation markup.

## Release plan

Phase 0: repository discovery, architecture, rights assumptions, parser and renderer spikes.
Phase 1: authentication, projects, uploads, extraction, dashboard.
Phase 2: reference library, parser, source registry, rights-aware retrieval foundation.
Phase 3: Story Bible and story understanding.
Phase 4: scene breakdown and scene-level generation.
Phase 5: continuity, editor, locks, and versioning.
Phase 6: formatting, DOCX/PDF exports, security, performance, and release hardening.
Do not delay a working MVP while attempting to assemble a massive global corpus. Use a small, authorized evaluation set first, then expand corpus coverage responsibly.

## First task for Claude Code

1. Inspect the repository without modifying files.
2. Report current stack, modules, tests, migrations, and uncommitted changes.
3. Identify conflicts with this specification.
4. Propose architecture, ERD, API boundaries, UI sitemap, data flows, threat model, risk register, and phase plan.
5. Identify external credentials and services required; never request secrets in plain text.
6. Identify corpus sources that require legal or permission review.
7. Create the documentation set listed above.
8. Recommend the smallest end-to-end Phase 1 vertical slice.
9. Wait for approval before destructive changes or irreversible architecture decisions.
10. Implement only the approved slice, run tests, verify real behavior, update status, and report evidence.

## Definition of done

A requirement is complete only when actual behavior exists, authorization and validation are enforced, failure behavior is handled, tests pass, documentation is current, and limitations are reported. A source file existing is not proof of functionality. A mock response is not a real AI integration. An export is not successful until the file is reopened and validated. A corpus source is not approved until its rights status is documented.

## Final product acceptance

A filmmaker can upload an original story and authorized references; inspect an evidence-linked Story Bible; approve a scene breakdown; generate scenes using relevant corpus intelligence; edit, lock, and version scenes; run continuity checks; and export a validated screenplay in the selected convention and language. The filmmaker retains creative control. The system communicates uncertainty honestly and protects unpublished creative work.
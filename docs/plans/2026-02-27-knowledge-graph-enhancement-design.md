# Knowledge Graph Enhancement Design

**Date:** 2026-02-27
**Branch:** feature/knowledge-graph-enhancement (from main)

## Overview

7 features to enhance the knowledge graph experience, delivered in 4 phases.

## Features

| # | Feature | Summary |
|---|---|---|
| 1 | Hierarchical Tags | Tree-structured tags replacing flat array |
| 2 | Memo Folders | Folder-based organization for memos |
| 3 | Edge Reason | AI explains why two memos are connected |
| 4 | Edge Strength Label | "strong/normal/weak" instead of numeric similarity |
| 5 | Custom XYZ Axes | Assign tags/categories to 3D graph axes |
| 6 | 3D Editing | Edit, create, delete memos + manage edges in 3D view |
| 7 | AI Gap Detection | Suggest intermediate knowledge between distant nodes |

## Phase 1: Data Foundation (Tags + Folders)

### 1a. Hierarchical Tags

**Problem:** AI freely generates tags, creating duplicates ("JavaScript", "JS", "JavaScript基礎").

**Solution:**

DB Schema:
```sql
CREATE TABLE tags (
    id UUID PRIMARY KEY,
    name VARCHAR NOT NULL UNIQUE,
    parent_id UUID REFERENCES tags(id) ON DELETE SET NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE memo_tags (
    memo_id UUID REFERENCES memos(id) ON DELETE CASCADE,
    tag_id UUID REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (memo_id, tag_id)
);
```

- Remove `memos.tags` ARRAY column (migrate existing data)
- AI prompt receives existing tag tree and chooses from it or proposes new tags with parent
- Frontend: tree-view tag filter, expand/collapse parent categories

**AI Prompt Change:**
```
既存タグツリー: {tag_tree_json}
上記の既存タグから選択するか、新規タグを提案してください。
新規タグには必ず親カテゴリを指定してください。
形式: {"summary": "...", "tags": ["existing_tag_name"], "new_tags": [{"name": "...", "parent": "existing_or_new_parent"}]}
```

### 1b. Memo Folders

**Problem:** Too many memos become hard to browse.

**Solution:**

DB Schema:
```sql
CREATE TABLE folders (
    id UUID PRIMARY KEY,
    name VARCHAR NOT NULL,
    parent_id UUID REFERENCES folders(id) ON DELETE CASCADE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

ALTER TABLE memos ADD COLUMN folder_id UUID REFERENCES folders(id) ON DELETE SET NULL;
```

API:
- `POST /folders` — Create folder
- `GET /folders` — Get folder tree
- `PATCH /folders/{id}` — Rename / move folder
- `DELETE /folders/{id}` — Delete folder (memos become unfiled)
- `PATCH /memos/{id}` — Add `folder_id` field to update request

Frontend:
- Sidebar folder tree on memo page
- Drag-and-drop memos into folders
- Folder selection filters memo list
- "未分類" virtual folder for memos without folder_id

## Phase 2: Graph Display Enhancement

### 2a. Edge Reason (AI Explanation)

**Problem:** Users see connections but don't know why memos are related.

**Solution:**
- New API: `GET /memos/edges/{source_id}/{target_id}/reason`
- On-demand generation (not precomputed for all edges)
- AI receives both memo contents + tags, returns 1-sentence explanation
- Cache reason in DB: `edge_reasons` table (source_id, target_id, reason, created_at)
- Frontend: Click edge → tooltip shows reason. Loading spinner while generating.

### 2b. Edge Strength Label

**Problem:** Numeric similarity (0.7234) is not intuitive.

**Solution (Frontend only):**
- `>= 0.8` → "関連: 強い" (thick line, bright color)
- `>= 0.6` → "関連: 普通" (medium line, standard color)
- `< 0.6` → "関連: 弱い" (thin line, dim color)
- Tooltip shows label instead of number
- Line thickness and color reflect strength

### 2c. Custom XYZ Axes

**Problem:** PCA axes have no semantic meaning.

**Solution:**
- New API: `POST /memos/graph/3d/custom-axes`
- Request body: `{"x_axis": "tag_name", "y_axis": "tag_name", "z_axis": "tag_name"}`
- For each memo, compute embedding similarity to each axis tag's representative embedding
- Position = (sim_to_x_tag, sim_to_y_tag, sim_to_z_tag) scaled to [-20, 20]
- Frontend: 3 dropdown selectors for X/Y/Z axis tags
- Axis labels shown in 3D scene
- Default: PCA mode (current behavior). Custom mode when axes selected.

## Phase 3: 3D Editing

### 3a. Node Editing

- Expand NodeDetailPanel with edit mode
- "編集" button → textarea for content editing
- "削除" button → confirmation dialog → DELETE API
- Save → PATCH API → invalidate graph cache → refetch

### 3b. New Memo Creation

- "+" floating button in 3D view
- Opens creation form (same as memo page form)
- After creation → graph refetch → new node appears

### 3c. Edge Management

- Shift+Click two nodes → "接続" / "切断" button appears
- Manual edges stored in `manual_edges` table:
  ```sql
  CREATE TABLE manual_edges (
      source_id UUID REFERENCES memos(id) ON DELETE CASCADE,
      target_id UUID REFERENCES memos(id) ON DELETE CASCADE,
      created_at TIMESTAMP NOT NULL DEFAULT NOW(),
      PRIMARY KEY (source_id, target_id)
  );
  ```
- Graph API merges AI-computed edges + manual edges
- Manual edges shown with different style (dashed line)

## Phase 4: AI Gap Detection

### Design

- New API: `POST /memos/graph/gaps`
- Detect memo pairs with similarity 0.3-0.6 (connected but distant)
- AI analyzes both memos and suggests intermediate knowledge topics
- Returns suggested nodes with `status: "suggested"`

Response:
```json
{
  "gaps": [
    {
      "source_id": "...",
      "target_id": "...",
      "similarity": 0.45,
      "suggestions": [
        {"title": "JavaScript基礎", "description": "ReactとPythonの間に..."}
      ]
    }
  ]
}
```

Frontend:
- Suggested nodes: dashed border, different color (amber/yellow)
- Click → "承認" (create as real memo) or "却下" (dismiss)
- Approved → POST /memos with suggested content

## Architecture Notes

- All new tables use onion architecture (Domain entity → Repository interface → PostgreSQL + InMemory impl)
- InMemory implementations must be maintained for tests
- Existing 30 tests must not break
- New features require new tests (unit + integration)

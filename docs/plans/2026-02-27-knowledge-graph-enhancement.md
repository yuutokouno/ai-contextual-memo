# Knowledge Graph Enhancement Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add 7 features (hierarchical tags, folders, edge reasons, strength labels, custom XYZ axes, 3D editing, AI gap detection) across 4 phases to enhance the knowledge graph.

**Architecture:** Onion architecture (Domain → Application → Infrastructure → Presentation). Each new domain concept gets entity + repository interface + InMemory impl + PostgreSQL impl + usecase + API endpoint + frontend integration. TDD throughout.

**Tech Stack:** Python 3.12 / FastAPI / SQLAlchemy / pgvector / React 19 / TypeScript / Three.js / React Flow / Tailwind v4

---

## Phase 1: Data Foundation (Hierarchical Tags + Folders)

### Task 1: Tag Domain Entity + Repository Interface

**Files:**
- Create: `app/domain/tag/entities/tag.py`
- Create: `app/domain/tag/repositories/tag_repository.py`
- Create: `app/domain/tag/__init__.py`
- Create: `app/domain/tag/entities/__init__.py`
- Create: `app/domain/tag/repositories/__init__.py`
- Test: `tests/unit/domain/test_tag_models.py`

**Step 1: Write the failing test**

```python
# tests/unit/domain/test_tag_models.py
import pytest
from app.domain.tag.entities.tag import Tag


@pytest.mark.unit
class TestTagEntity:
    def test_タグを名前と親IDで作成できる(self) -> None:
        tag = Tag(name="React")
        assert tag.name == "React"
        assert tag.parent_id is None
        assert tag.id is not None

    def test_親IDを指定してタグを作成できる(self) -> None:
        from uuid import uuid4

        parent_id = uuid4()
        tag = Tag(name="React Hooks", parent_id=parent_id)
        assert tag.parent_id == parent_id
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest tests/unit/domain/test_tag_models.py -v`
Expected: FAIL — ModuleNotFoundError

**Step 3: Write minimal implementation**

```python
# app/domain/tag/__init__.py
(empty)

# app/domain/tag/entities/__init__.py
(empty)

# app/domain/tag/entities/tag.py
from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class Tag(BaseModel):
    """Tag entity with optional parent for hierarchy."""

    id: UUID = Field(default_factory=uuid4)
    name: str
    parent_id: UUID | None = None
    created_at: datetime = Field(default_factory=datetime.now)
```

```python
# app/domain/tag/repositories/__init__.py
(empty)

# app/domain/tag/repositories/tag_repository.py
from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.tag.entities.tag import Tag


class ITagRepository(ABC):
    """Interface for tag persistence operations."""

    @abstractmethod
    def save(self, tag: Tag) -> None: ...

    @abstractmethod
    def get_all(self) -> list[Tag]: ...

    @abstractmethod
    def get_by_id(self, tag_id: UUID) -> Tag | None: ...

    @abstractmethod
    def get_by_name(self, name: str) -> Tag | None: ...

    @abstractmethod
    def get_children(self, parent_id: UUID) -> list[Tag]: ...

    @abstractmethod
    def delete(self, tag_id: UUID) -> bool: ...
```

**Step 4: Run test to verify it passes**

Run: `uv run pytest tests/unit/domain/test_tag_models.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/domain/tag/ tests/unit/domain/test_tag_models.py
git commit -m "feat: add Tag domain entity and repository interface"
```

---

### Task 2: InMemory Tag Repository

**Files:**
- Create: `app/infrastructure/tag/__init__.py`
- Create: `app/infrastructure/tag/in_memory_tag_repository.py`
- Test: `tests/unit/domain/test_tag_models.py` (extend)

**Step 1: Write the failing test**

```python
# Add to tests/unit/domain/test_tag_models.py
from app.infrastructure.tag.in_memory_tag_repository import InMemoryTagRepository


@pytest.mark.unit
class TestInMemoryTagRepository:
    def test_タグを保存して取得できる(self) -> None:
        repo = InMemoryTagRepository()
        tag = Tag(name="Python")
        repo.save(tag)
        assert repo.get_by_id(tag.id) == tag

    def test_名前でタグを検索できる(self) -> None:
        repo = InMemoryTagRepository()
        tag = Tag(name="Python")
        repo.save(tag)
        assert repo.get_by_name("Python") == tag
        assert repo.get_by_name("Java") is None

    def test_子タグを取得できる(self) -> None:
        repo = InMemoryTagRepository()
        parent = Tag(name="プログラミング")
        child1 = Tag(name="Python", parent_id=parent.id)
        child2 = Tag(name="JavaScript", parent_id=parent.id)
        repo.save(parent)
        repo.save(child1)
        repo.save(child2)
        children = repo.get_children(parent.id)
        assert len(children) == 2

    def test_全タグを取得できる(self) -> None:
        repo = InMemoryTagRepository()
        repo.save(Tag(name="A"))
        repo.save(Tag(name="B"))
        assert len(repo.get_all()) == 2

    def test_タグを削除できる(self) -> None:
        repo = InMemoryTagRepository()
        tag = Tag(name="Python")
        repo.save(tag)
        assert repo.delete(tag.id) is True
        assert repo.get_by_id(tag.id) is None
        assert repo.delete(tag.id) is False
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest tests/unit/domain/test_tag_models.py::TestInMemoryTagRepository -v`
Expected: FAIL — ModuleNotFoundError

**Step 3: Write minimal implementation**

```python
# app/infrastructure/tag/__init__.py
(empty)

# app/infrastructure/tag/in_memory_tag_repository.py
from uuid import UUID

from app.domain.tag.entities.tag import Tag
from app.domain.tag.repositories.tag_repository import ITagRepository


class InMemoryTagRepository(ITagRepository):
    """In-memory implementation of ITagRepository."""

    def __init__(self) -> None:
        self._storage: dict[UUID, Tag] = {}

    def save(self, tag: Tag) -> None:
        self._storage[tag.id] = tag

    def get_all(self) -> list[Tag]:
        return list(self._storage.values())

    def get_by_id(self, tag_id: UUID) -> Tag | None:
        return self._storage.get(tag_id)

    def get_by_name(self, name: str) -> Tag | None:
        for tag in self._storage.values():
            if tag.name == name:
                return tag
        return None

    def get_children(self, parent_id: UUID) -> list[Tag]:
        return [t for t in self._storage.values() if t.parent_id == parent_id]

    def delete(self, tag_id: UUID) -> bool:
        if tag_id in self._storage:
            del self._storage[tag_id]
            return True
        return False
```

**Step 4: Run test to verify it passes**

Run: `uv run pytest tests/unit/domain/test_tag_models.py -v`
Expected: ALL PASS

**Step 5: Commit**

```bash
git add app/infrastructure/tag/ tests/unit/domain/test_tag_models.py
git commit -m "feat: add InMemory tag repository implementation"
```

---

### Task 3: Folder Domain Entity + InMemory Repository

**Files:**
- Create: `app/domain/folder/entities/folder.py`
- Create: `app/domain/folder/repositories/folder_repository.py`
- Create: `app/domain/folder/__init__.py`
- Create: `app/domain/folder/entities/__init__.py`
- Create: `app/domain/folder/repositories/__init__.py`
- Create: `app/infrastructure/folder/__init__.py`
- Create: `app/infrastructure/folder/in_memory_folder_repository.py`
- Modify: `app/domain/memo/entities/memo.py` — add `folder_id` field
- Test: `tests/unit/domain/test_folder_models.py`

**Step 1: Write the failing test**

```python
# tests/unit/domain/test_folder_models.py
import pytest
from uuid import uuid4
from app.domain.folder.entities.folder import Folder
from app.infrastructure.folder.in_memory_folder_repository import InMemoryFolderRepository


@pytest.mark.unit
class TestFolderEntity:
    def test_フォルダを名前で作成できる(self) -> None:
        folder = Folder(name="プログラミング")
        assert folder.name == "プログラミング"
        assert folder.parent_id is None

    def test_入れ子フォルダを作成できる(self) -> None:
        parent_id = uuid4()
        folder = Folder(name="Python", parent_id=parent_id)
        assert folder.parent_id == parent_id


@pytest.mark.unit
class TestInMemoryFolderRepository:
    def test_フォルダの保存と取得(self) -> None:
        repo = InMemoryFolderRepository()
        folder = Folder(name="テスト")
        repo.save(folder)
        assert repo.get_by_id(folder.id) == folder

    def test_子フォルダの取得(self) -> None:
        repo = InMemoryFolderRepository()
        parent = Folder(name="親")
        child = Folder(name="子", parent_id=parent.id)
        repo.save(parent)
        repo.save(child)
        assert len(repo.get_children(parent.id)) == 1

    def test_全フォルダ取得(self) -> None:
        repo = InMemoryFolderRepository()
        repo.save(Folder(name="A"))
        repo.save(Folder(name="B"))
        assert len(repo.get_all()) == 2

    def test_フォルダ削除(self) -> None:
        repo = InMemoryFolderRepository()
        folder = Folder(name="削除対象")
        repo.save(folder)
        assert repo.delete(folder.id) is True
        assert repo.get_by_id(folder.id) is None
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest tests/unit/domain/test_folder_models.py -v`
Expected: FAIL

**Step 3: Write minimal implementation**

```python
# app/domain/folder/entities/folder.py
from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class Folder(BaseModel):
    """Folder entity for organizing memos."""

    id: UUID = Field(default_factory=uuid4)
    name: str
    parent_id: UUID | None = None
    created_at: datetime = Field(default_factory=datetime.now)
```

```python
# app/domain/folder/repositories/folder_repository.py
from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.folder.entities.folder import Folder


class IFolderRepository(ABC):

    @abstractmethod
    def save(self, folder: Folder) -> None: ...

    @abstractmethod
    def get_all(self) -> list[Folder]: ...

    @abstractmethod
    def get_by_id(self, folder_id: UUID) -> Folder | None: ...

    @abstractmethod
    def get_children(self, parent_id: UUID) -> list[Folder]: ...

    @abstractmethod
    def delete(self, folder_id: UUID) -> bool: ...
```

```python
# app/infrastructure/folder/in_memory_folder_repository.py
from uuid import UUID

from app.domain.folder.entities.folder import Folder
from app.domain.folder.repositories.folder_repository import IFolderRepository


class InMemoryFolderRepository(IFolderRepository):

    def __init__(self) -> None:
        self._storage: dict[UUID, Folder] = {}

    def save(self, folder: Folder) -> None:
        self._storage[folder.id] = folder

    def get_all(self) -> list[Folder]:
        return list(self._storage.values())

    def get_by_id(self, folder_id: UUID) -> Folder | None:
        return self._storage.get(folder_id)

    def get_children(self, parent_id: UUID) -> list[Folder]:
        return [f for f in self._storage.values() if f.parent_id == parent_id]

    def delete(self, folder_id: UUID) -> bool:
        if folder_id in self._storage:
            del self._storage[folder_id]
            return True
        return False
```

Also modify Memo entity to add `folder_id`:

```python
# app/domain/memo/entities/memo.py — add folder_id field
class Memo(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    content: str
    summary: str | None = None
    tags: list[str] = Field(default_factory=list)
    embedding: list[float] | None = None
    folder_id: UUID | None = None  # NEW
    created_at: datetime = Field(default_factory=datetime.now)
```

Create all `__init__.py` files for domain/folder and infrastructure/folder.

**Step 4: Run tests**

Run: `uv run pytest tests/unit/ -v`
Expected: ALL PASS (including existing tests — folder_id is optional so backwards compatible)

**Step 5: Commit**

```bash
git add app/domain/folder/ app/infrastructure/folder/ app/domain/memo/entities/memo.py tests/unit/domain/test_folder_models.py
git commit -m "feat: add Folder entity, repository, and memo folder_id field"
```

---

### Task 4: Tag + Folder Usecase Layer

**Files:**
- Create: `app/application/tag/tag_usecase.py`
- Create: `app/application/tag/__init__.py`
- Create: `app/application/folder/folder_usecase.py`
- Create: `app/application/folder/__init__.py`
- Modify: `app/application/memo/memo_usecase.py` — update to use tag repository
- Test: `tests/unit/usecase/test_tag_usecase.py`
- Test: `tests/unit/usecase/test_folder_usecase.py`

**Step 1: Write the failing tests**

```python
# tests/unit/usecase/test_tag_usecase.py
import pytest
from app.application.tag.tag_usecase import TagUsecase
from app.infrastructure.tag.in_memory_tag_repository import InMemoryTagRepository


@pytest.mark.unit
class TestTagUsecase:
    @pytest.fixture
    def usecase(self) -> TagUsecase:
        return TagUsecase(repository=InMemoryTagRepository())

    def test_タグを作成できる(self, usecase: TagUsecase) -> None:
        tag = usecase.create_tag("Python")
        assert tag.name == "Python"
        assert tag.parent_id is None

    def test_親タグ付きで作成できる(self, usecase: TagUsecase) -> None:
        parent = usecase.create_tag("プログラミング")
        child = usecase.create_tag("Python", parent_id=parent.id)
        assert child.parent_id == parent.id

    def test_同じ名前のタグは既存を返す(self, usecase: TagUsecase) -> None:
        tag1 = usecase.get_or_create_tag("Python")
        tag2 = usecase.get_or_create_tag("Python")
        assert tag1.id == tag2.id

    def test_タグツリーを取得できる(self, usecase: TagUsecase) -> None:
        parent = usecase.create_tag("プログラミング")
        usecase.create_tag("Python", parent_id=parent.id)
        usecase.create_tag("JavaScript", parent_id=parent.id)
        tree = usecase.get_tag_tree()
        assert len(tree) >= 1
```

```python
# tests/unit/usecase/test_folder_usecase.py
import pytest
from app.application.folder.folder_usecase import FolderUsecase
from app.infrastructure.folder.in_memory_folder_repository import InMemoryFolderRepository


@pytest.mark.unit
class TestFolderUsecase:
    @pytest.fixture
    def usecase(self) -> FolderUsecase:
        return FolderUsecase(repository=InMemoryFolderRepository())

    def test_フォルダを作成できる(self, usecase: FolderUsecase) -> None:
        folder = usecase.create_folder("プログラミング")
        assert folder.name == "プログラミング"

    def test_フォルダツリーを取得できる(self, usecase: FolderUsecase) -> None:
        parent = usecase.create_folder("親")
        usecase.create_folder("子", parent_id=parent.id)
        tree = usecase.get_folder_tree()
        assert len(tree) >= 1

    def test_フォルダを削除できる(self, usecase: FolderUsecase) -> None:
        folder = usecase.create_folder("削除対象")
        assert usecase.delete_folder(folder.id) is True
```

**Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/unit/usecase/test_tag_usecase.py tests/unit/usecase/test_folder_usecase.py -v`
Expected: FAIL

**Step 3: Write minimal implementations**

```python
# app/application/tag/tag_usecase.py
from uuid import UUID

from app.domain.tag.entities.tag import Tag
from app.domain.tag.repositories.tag_repository import ITagRepository


class TagTreeNode:
    """Tag with children for tree representation."""

    def __init__(self, tag: Tag, children: list["TagTreeNode"] | None = None) -> None:
        self.tag = tag
        self.children = children or []


class TagUsecase:
    def __init__(self, repository: ITagRepository) -> None:
        self._repository = repository

    def create_tag(self, name: str, parent_id: UUID | None = None) -> Tag:
        tag = Tag(name=name, parent_id=parent_id)
        self._repository.save(tag)
        return tag

    def get_or_create_tag(self, name: str, parent_id: UUID | None = None) -> Tag:
        existing = self._repository.get_by_name(name)
        if existing is not None:
            return existing
        return self.create_tag(name, parent_id)

    def get_all_tags(self) -> list[Tag]:
        return self._repository.get_all()

    def get_tag_tree(self) -> list[TagTreeNode]:
        all_tags = self._repository.get_all()
        roots = [t for t in all_tags if t.parent_id is None]
        return [self._build_subtree(root, all_tags) for root in roots]

    def _build_subtree(self, tag: Tag, all_tags: list[Tag]) -> TagTreeNode:
        children = [t for t in all_tags if t.parent_id == tag.id]
        child_nodes = [self._build_subtree(c, all_tags) for c in children]
        return TagTreeNode(tag=tag, children=child_nodes)

    def delete_tag(self, tag_id: UUID) -> bool:
        return self._repository.delete(tag_id)
```

```python
# app/application/folder/folder_usecase.py
from uuid import UUID

from app.domain.folder.entities.folder import Folder
from app.domain.folder.repositories.folder_repository import IFolderRepository


class FolderTreeNode:
    """Folder with children for tree representation."""

    def __init__(self, folder: Folder, children: list["FolderTreeNode"] | None = None) -> None:
        self.folder = folder
        self.children = children or []


class FolderUsecase:
    def __init__(self, repository: IFolderRepository) -> None:
        self._repository = repository

    def create_folder(self, name: str, parent_id: UUID | None = None) -> Folder:
        folder = Folder(name=name, parent_id=parent_id)
        self._repository.save(folder)
        return folder

    def get_folder_tree(self) -> list[FolderTreeNode]:
        all_folders = self._repository.get_all()
        roots = [f for f in all_folders if f.parent_id is None]
        return [self._build_subtree(root, all_folders) for root in roots]

    def _build_subtree(self, folder: Folder, all_folders: list[Folder]) -> FolderTreeNode:
        children = [f for f in all_folders if f.parent_id == folder.id]
        child_nodes = [self._build_subtree(c, all_folders) for c in children]
        return FolderTreeNode(folder=folder, children=child_nodes)

    def rename_folder(self, folder_id: UUID, name: str) -> Folder | None:
        folder = self._repository.get_by_id(folder_id)
        if folder is None:
            return None
        folder.name = name
        self._repository.save(folder)
        return folder

    def delete_folder(self, folder_id: UUID) -> bool:
        return self._repository.delete(folder_id)
```

Create `__init__.py` files for `app/application/tag/` and `app/application/folder/`.

**Step 4: Run all tests**

Run: `uv run pytest tests/unit/ -v`
Expected: ALL PASS

**Step 5: Commit**

```bash
git add app/application/tag/ app/application/folder/ tests/unit/usecase/
git commit -m "feat: add Tag and Folder usecase layers"
```

---

### Task 5: Update AI Prompt for Hierarchical Tags

**Files:**
- Modify: `app/domain/memo/services/ai_client.py` — add `existing_tags` parameter
- Modify: `app/infrastructure/memo/external/claude_client.py` — new prompt with tag tree
- Modify: `app/infrastructure/memo/external/null_ai_client.py` — update signature
- Modify: `app/application/memo/memo_usecase.py` — pass tag tree to AI
- Modify: `tests/conftest.py` — update StubAIClient and FailingAIClient
- Test: `tests/unit/usecase/test_memo_usecase.py` (extend)

**Step 1: Write the failing test**

```python
# Add to tests/unit/usecase/test_memo_usecase.py
def test_メモ作成時にAIが既存タグから選択する(self, usecase: MemoUsecase) -> None:
    memo = usecase.create_memo("React Hooksについて学んだ")
    assert memo.tags == ["test-tag"]  # StubAIClient returns fixed tag
```

**Step 2: Run test to verify current behavior**

Run: `uv run pytest tests/unit/usecase/test_memo_usecase.py -v`
Expected: PASS (existing behavior)

**Step 3: Modify AI client interface**

Add `existing_tags` parameter to `analyze_memo`:

```python
# app/domain/memo/services/ai_client.py
class MemoAnalysisResult(BaseModel):
    summary: str | None = None
    tags: list[str] = Field(default_factory=list)
    new_tags: list[dict[str, str]] = Field(default_factory=list)
    # new_tags format: [{"name": "React Hooks", "parent": "React"}]

class IAIClient(ABC):
    @abstractmethod
    def analyze_memo(self, content: str, existing_tags: list[str] | None = None) -> MemoAnalysisResult: ...
```

Update `ClaudeClient.analyze_memo` to include tag tree in prompt:

```python
# In claude_client.py
def analyze_memo(self, content: str, existing_tags: list[str] | None = None) -> MemoAnalysisResult:
    tag_context = ""
    if existing_tags:
        tag_context = f"\n既存タグ一覧: {', '.join(existing_tags)}\n上記から選択するか、新規タグを提案してください。新規タグには親カテゴリを指定してください。"

    system = ANALYZE_SYSTEM_PROMPT + tag_context
    # ... rest of implementation
```

Update `NullAIClient`, `StubAIClient`, `FailingAIClient` signatures.

Update `MemoUsecase.create_memo` to fetch existing tags and pass to AI.

**Step 4: Run ALL tests**

Run: `uv run pytest -v`
Expected: ALL PASS

**Step 5: Commit**

```bash
git add app/domain/memo/services/ai_client.py app/infrastructure/memo/external/ app/application/memo/memo_usecase.py tests/conftest.py
git commit -m "feat: update AI prompt to support hierarchical tag selection"
```

---

### Task 6: Tag + Folder API Endpoints

**Files:**
- Create: `app/presentation/tag/api/tag_api.py`
- Create: `app/presentation/tag/schemas/tag_schemas.py`
- Create: `app/presentation/folder/api/folder_api.py`
- Create: `app/presentation/folder/schemas/folder_schemas.py`
- Modify: `app/presentation/memo/api/memo_api.py` — include tag/folder routers
- Modify: `app/presentation/memo/schemas/memo_schemas.py` — add folder_id
- Modify: `app/di/memo.py` — wire tag/folder dependencies
- Test: `tests/unit/usecase/test_tag_api.py`
- Test: `tests/unit/usecase/test_folder_api.py`

**Step 1: Write the failing test**

```python
# tests/unit/usecase/test_tag_api.py
import pytest
from fastapi.testclient import TestClient

@pytest.mark.unit
class TestTagAPI:
    def test_タグ作成で201が返る(self, client: TestClient) -> None:
        response = client.post("/tags", json={"name": "Python"})
        assert response.status_code == 201
        assert response.json()["name"] == "Python"

    def test_タグ一覧取得(self, client: TestClient) -> None:
        client.post("/tags", json={"name": "Python"})
        response = client.get("/tags")
        assert response.status_code == 200
        assert len(response.json()) >= 1
```

```python
# tests/unit/usecase/test_folder_api.py
import pytest
from fastapi.testclient import TestClient

@pytest.mark.unit
class TestFolderAPI:
    def test_フォルダ作成で201が返る(self, client: TestClient) -> None:
        response = client.post("/folders", json={"name": "プログラミング"})
        assert response.status_code == 201

    def test_フォルダ一覧取得(self, client: TestClient) -> None:
        client.post("/folders", json={"name": "プログラミング"})
        response = client.get("/folders")
        assert response.status_code == 200

    def test_メモにフォルダIDを設定できる(self, client: TestClient) -> None:
        folder_resp = client.post("/folders", json={"name": "テスト"})
        folder_id = folder_resp.json()["id"]
        memo_resp = client.post("/memos", json={"content": "test memo"})
        memo_id = memo_resp.json()["id"]
        update_resp = client.patch(f"/memos/{memo_id}", json={"folder_id": folder_id})
        assert update_resp.status_code == 200
```

**Step 2-5: Implement schemas, routes, DI wiring, run tests, commit**

Schemas:
```python
# app/presentation/tag/schemas/tag_schemas.py
class CreateTagRequest(BaseModel):
    name: str
    parent_id: UUID | None = None

class TagResponse(BaseModel):
    id: UUID
    name: str
    parent_id: UUID | None = None
    created_at: datetime

class TagTreeResponse(BaseModel):
    tag: TagResponse
    children: list["TagTreeResponse"] = Field(default_factory=list)
```

```python
# app/presentation/folder/schemas/folder_schemas.py
class CreateFolderRequest(BaseModel):
    name: str
    parent_id: UUID | None = None

class FolderResponse(BaseModel):
    id: UUID
    name: str
    parent_id: UUID | None = None
    created_at: datetime

class UpdateFolderRequest(BaseModel):
    name: str | None = None
```

Update `UpdateMemoRequest` to accept optional `folder_id`:
```python
class UpdateMemoRequest(BaseModel):
    content: str | None = None
    folder_id: UUID | None = None
```

Update `MemoResponse` to include `folder_id`.

Wire routes into main app with `app.include_router()`.

**Commit:**
```bash
git commit -m "feat: add Tag and Folder API endpoints"
```

---

### Task 7: PostgreSQL Models for Tags + Folders

**Files:**
- Create: `app/infrastructure/tag/db/models/tag_model.py`
- Create: `app/infrastructure/tag/db/repositories/tag_repository_impl.py`
- Create: `app/infrastructure/folder/db/models/folder_model.py`
- Create: `app/infrastructure/folder/db/repositories/folder_repository_impl.py`
- Modify: `app/infrastructure/memo/db/models/memo_model.py` — add folder_id column
- Test: Integration tests with real DB

**Step 1: Write DB models**

```python
# app/infrastructure/tag/db/models/tag_model.py
class TagRow(Base):
    __tablename__ = "tags"
    id = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = mapped_column(String, nullable=False, unique=True)
    parent_id = mapped_column(UUID(as_uuid=True), ForeignKey("tags.id", ondelete="SET NULL"), nullable=True)
    created_at = mapped_column(DateTime, nullable=False, default=datetime.now)

class MemoTagRow(Base):
    __tablename__ = "memo_tags"
    memo_id = mapped_column(UUID(as_uuid=True), ForeignKey("memos.id", ondelete="CASCADE"), primary_key=True)
    tag_id = mapped_column(UUID(as_uuid=True), ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)
```

```python
# app/infrastructure/folder/db/models/folder_model.py
class FolderRow(Base):
    __tablename__ = "folders"
    id = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name = mapped_column(String, nullable=False)
    parent_id = mapped_column(UUID(as_uuid=True), ForeignKey("folders.id", ondelete="CASCADE"), nullable=True)
    created_at = mapped_column(DateTime, nullable=False, default=datetime.now)
```

Add to MemoRow:
```python
folder_id: Mapped[uuid.UUID | None] = mapped_column(
    UUID(as_uuid=True), ForeignKey("folders.id", ondelete="SET NULL"), nullable=True
)
```

**Step 2-5: Implement PostgreSQL repositories, update DI container, run integration tests, commit**

```bash
git commit -m "feat: add PostgreSQL models for tags and folders"
```

---

### Task 8: Frontend — Tag Tree + Folder Sidebar

**Files:**
- Create: `frontend/src/entities/tag/model/types.ts`
- Create: `frontend/src/entities/tag/api/tag-api.ts`
- Create: `frontend/src/entities/folder/model/types.ts`
- Create: `frontend/src/entities/folder/api/folder-api.ts`
- Create: `frontend/src/features/tag/` — hooks
- Create: `frontend/src/features/folder/` — hooks
- Create: `frontend/src/widgets/folder/folder-tree.tsx`
- Modify: `frontend/src/pages/memo/memo-page.tsx` — add folder sidebar + tag tree filter
- Modify: `frontend/src/entities/memo/model/types.ts` — add folder_id

**Implementation outline (no TDD for frontend — manual verification):**

1. Add types for Tag, Folder, TagTree, FolderTree
2. Add API clients for tags and folders
3. Create React Query hooks (useTagTree, useFolderTree, useCreateFolder, etc.)
4. Build FolderTree sidebar widget with expand/collapse
5. Update MemoPage layout to include sidebar
6. Update tag filter to use hierarchical tree view
7. Add drag-and-drop for memo → folder assignment

**Commit:**
```bash
git commit -m "feat: add folder sidebar and hierarchical tag tree to frontend"
```

---

### Task 9: Run Full Test Suite + Lint

**Step 1:** `uv run pytest -v` — all tests pass
**Step 2:** `uv run ruff check .` — no lint errors
**Step 3:** `uv run mypy app/` — no type errors
**Step 4:** Manual test with `make up` — verify UI works

**Commit:**
```bash
git commit -m "chore: Phase 1 complete — hierarchical tags and folders"
```

---

## Phase 2: Graph Display Enhancement

### Task 10: Edge Reason — Backend

**Files:**
- Create: `app/domain/memo/entities/edge_reason.py`
- Modify: `app/domain/memo/services/ai_client.py` — add `explain_connection` method
- Modify: `app/infrastructure/memo/external/claude_client.py` — implement explanation
- Modify: `app/infrastructure/memo/external/null_ai_client.py` — stub
- Create: `app/application/memo/edge_reason_usecase.py`
- Modify: `app/presentation/memo/api/memo_api.py` — new endpoint
- Test: `tests/unit/usecase/test_edge_reason.py`

**Design:**
- New method `IAIClient.explain_connection(memo_a: Memo, memo_b: Memo) -> str`
- New endpoint: `GET /memos/edges/{source_id}/{target_id}/reason`
- Returns `{"reason": "Both memos discuss..."}`
- On-demand generation (not precomputed)

```python
# test
@pytest.mark.unit
class TestEdgeReason:
    def test_2つのメモの接続理由を取得できる(self) -> None:
        # ... create two memos, get reason
        reason = usecase.get_edge_reason(memo_a.id, memo_b.id)
        assert isinstance(reason, str)
        assert len(reason) > 0
```

**Commit:**
```bash
git commit -m "feat: add edge reason API — AI explains memo connections"
```

---

### Task 11: Edge Strength Label — Frontend Only

**Files:**
- Modify: `frontend/src/widgets/graph/graph-viewer.tsx` — label display
- Modify: `frontend/src/widgets/graph/graph-3d-viewer.tsx` — label display
- Modify: `frontend/src/widgets/graph/node-detail-panel.tsx` — label in related nodes

**Implementation:**

Add utility function:
```typescript
// frontend/src/shared/lib/edge-strength.ts
export type EdgeStrength = "強い" | "普通" | "弱い";

export function getEdgeStrength(similarity: number): EdgeStrength {
  if (similarity >= 0.8) return "強い";
  if (similarity >= 0.6) return "普通";
  return "弱い";
}

export function getStrengthColor(strength: EdgeStrength): string {
  switch (strength) {
    case "強い": return "rgba(199, 210, 254, 0.8)";
    case "普通": return "rgba(129, 140, 248, 0.5)";
    case "弱い": return "rgba(99, 102, 241, 0.25)";
  }
}
```

Replace numeric similarity display with labels in:
- 2D edge tooltips: `"0.83"` → `"関連: 強い"`
- 3D edge tooltips
- NodeDetailPanel related nodes list: `"0.83"` → `"強い"`

**Commit:**
```bash
git commit -m "feat: display edge strength as labels instead of numbers"
```

---

### Task 12: Custom XYZ Axes — Backend

**Files:**
- Modify: `app/application/memo/memo_usecase.py` — new method `get_graph_3d_custom_axes`
- Modify: `app/presentation/memo/api/memo_api.py` — new endpoint
- Modify: `app/presentation/memo/schemas/memo_schemas.py` — new request/response
- Test: `tests/unit/usecase/test_custom_axes.py`

**Design:**
- `POST /memos/graph/3d/custom-axes` with body `{"x_axis": "tag", "y_axis": "tag", "z_axis": "tag"}`
- For each axis tag, compute a "representative embedding" (average embedding of all memos with that tag)
- For each memo, position = (cosine_sim to x_axis embedding, cosine_sim to y_axis embedding, cosine_sim to z_axis embedding)
- Scale to [-20, 20]

```python
# test
@pytest.mark.unit
class TestCustomAxes:
    def test_カスタム軸で3Dグラフを生成できる(self) -> None:
        # Create memos with known tags
        # Request custom axes
        result = usecase.get_graph_3d_custom_axes(
            x_axis="Python", y_axis="数学", z_axis="物理学"
        )
        assert len(result.nodes) > 0
        for node in result.nodes:
            assert -20.0 <= node.position.x <= 20.0
```

**Commit:**
```bash
git commit -m "feat: add custom XYZ axes API for 3D graph"
```

---

### Task 13: Custom XYZ Axes — Frontend

**Files:**
- Create: `frontend/src/widgets/graph/axis-selector.tsx`
- Modify: `frontend/src/pages/graph/graph-page.tsx` — add axis controls
- Modify: `frontend/src/entities/graph/api/graph-api.ts` — new API call
- Modify: `frontend/src/features/graph/` — new hook

**Implementation:**
- 3 dropdown selectors for X/Y/Z axis (populated from tag list)
- Default mode: PCA (current behavior)
- Custom mode: when any axis is selected
- Axis labels rendered in 3D scene using `<Text>` from drei

**Commit:**
```bash
git commit -m "feat: add axis selector UI for custom 3D graph layout"
```

---

## Phase 3: 3D Editing

### Task 14: Node Edit/Delete in 3D Detail Panel

**Files:**
- Modify: `frontend/src/widgets/graph/node-detail-panel.tsx` — add edit/delete
- Add: mutation hooks for update/delete that also invalidate graph queries

**Implementation:**
- Add "編集" button → textarea mode (same as MemoPage)
- Add "削除" button → confirmation dialog
- On save → `PATCH /memos/{id}` → invalidate `["memos"]`, `["graph"]`, `["graph3d"]`
- On delete → `DELETE /memos/{id}` → invalidate queries + close panel

**Commit:**
```bash
git commit -m "feat: add edit and delete functionality to 3D node detail panel"
```

---

### Task 15: New Memo Creation in 3D View

**Files:**
- Create: `frontend/src/widgets/graph/create-memo-dialog.tsx`
- Modify: `frontend/src/pages/graph/graph-page.tsx` — add "+" button

**Implementation:**
- Floating "+" button in bottom-right of graph view
- Click → opens modal/dialog with textarea
- Submit → `POST /memos` → invalidate graph queries → new node appears

**Commit:**
```bash
git commit -m "feat: add new memo creation from 3D graph view"
```

---

### Task 16: Manual Edge Management

**Files:**
- Create: `app/domain/memo/entities/manual_edge.py`
- Create: `app/domain/memo/repositories/manual_edge_repository.py`
- Create: `app/infrastructure/memo/db/repositories/in_memory_manual_edge_repository.py`
- Modify: `app/application/memo/memo_usecase.py` — merge manual + computed edges
- New endpoints: `POST /memos/edges/manual`, `DELETE /memos/edges/manual`
- Frontend: Shift+Click two nodes → connect/disconnect button
- Test: unit + integration

**Design:**
- ManualEdge entity: source_id, target_id, created_at
- Manual edges shown as dashed lines in graph
- Graph API merges computed edges (solid) + manual edges (dashed, similarity=1.0)

**Commit:**
```bash
git commit -m "feat: add manual edge management for 3D graph"
```

---

## Phase 4: AI Gap Detection

### Task 17: Gap Detection Backend

**Files:**
- Modify: `app/domain/memo/services/ai_client.py` — add `suggest_gap_knowledge` method
- Modify: `app/infrastructure/memo/external/claude_client.py` — implement
- Create: `app/application/memo/gap_detection_usecase.py`
- New endpoint: `POST /memos/graph/gaps`
- Test: unit tests

**Design:**
- Find memo pairs with similarity 0.3-0.6 (connected but distant)
- For each pair, ask AI: "What knowledge is missing between these two topics?"
- Return suggestions with title + description

```python
class GapSuggestion(BaseModel):
    source_id: str
    target_id: str
    similarity: float
    suggestions: list[dict[str, str]]  # [{"title": "...", "description": "..."}]
```

**Commit:**
```bash
git commit -m "feat: add AI gap detection for knowledge graph"
```

---

### Task 18: Gap Detection Frontend

**Files:**
- Create: `frontend/src/widgets/graph/gap-suggestions-panel.tsx`
- Modify: `frontend/src/pages/graph/graph-page.tsx` — add gap detection button
- Modify: `frontend/src/widgets/graph/graph-3d-viewer.tsx` — render suggested nodes

**Implementation:**
- "ギャップ検出" button in graph toolbar
- Click → API call → display suggestions panel
- Suggested nodes: amber/yellow color, dashed border, pulsing animation
- Each suggestion: "承認" (create as real memo) or "却下" (dismiss)
- Approved → `POST /memos` with suggested content

**Commit:**
```bash
git commit -m "feat: add gap detection UI with suggestion approval flow"
```

---

### Task 19: Final Integration Test + Cleanup

**Step 1:** `make check` — lint + all tests pass
**Step 2:** Manual end-to-end test with real data (72 memos already in DB)
**Step 3:** Verify all 4 phases work together

**Commit:**
```bash
git commit -m "chore: final integration verification for knowledge graph enhancement"
```

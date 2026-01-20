# Quick Reference: Optimistic Updates

## 🚀 Three Lines to Speed Up Your UI

### Before (Slow - Wait for API):
```jsx
const handleClick = async () => {
  await api.updateCase(id, data);  // User waits 200-500ms
  setCases([...]); // Then UI updates
};
```

### After (Fast - Instant UI):
```jsx
const { list: cases, updateItem } = useOptimisticList(cases);

const handleClick = async () => {
  await updateItem(
    () => api.updateCase(id, data),  // Runs in background
    id,
    data  // UI updates instantly (0ms)
  );
};
```

---

## Hook Cheat Sheet

### useOptimisticList() - For Lists
```jsx
const { list, addItem, updateItem, removeItem } = useOptimisticList(items);

// Add
await addItem(() => api.create(data), newItem);

// Update
await updateItem(() => api.update(id, data), id, data);

// Delete
await removeItem(() => api.delete(id), id);
```

### useOptimisticToggle() - For Buttons
```jsx
const { value, toggleStatus, isLoading } = useOptimisticToggle(
  initialValue,
  async (newVal) => api.update(newVal)
);

<button onClick={() => toggleStatus('approved')} disabled={isLoading}>
  {isLoading ? 'Loading...' : `Status: ${value}`}
</button>
```

### useOptimisticForm() - For Forms
```jsx
const { formState, setFormState, submitForm, isPending } = useOptimisticForm(
  initialState,
  () => toast.success('Saved!')
);

<form onSubmit={(e) => {
  e.preventDefault();
  submitForm(() => api.update(formState));
}}>
  <input value={formState.field} onChange={...} />
  <button disabled={isPending}>{isPending ? 'Saving...' : 'Save'}</button>
</form>
```

---

## Performance Impact

| Operation | Before | After | Gain |
|-----------|--------|-------|------|
| Status Update | 300ms | 0ms | **Instant** |
| Create Item | 400ms | 0ms | **Instant** |
| Delete Item | 200ms | 0ms | **Instant** |

---

## Real-World Example: Case Status Update

**❌ WITHOUT Optimistic Update:**
```jsx
const handleStatusChange = async (caseId, newStatus) => {
  try {
    setLoading(true);
    await updateCase(caseId, { status: newStatus });  // User waits here
    setCases(cases.map(c => c.id === caseId ? {...c, status: newStatus} : c));
  } finally {
    setLoading(false);
  }
};

// Render
<select onChange={(e) => handleStatusChange(case.id, e.target.value)}>
  {/* Dropdown appears frozen for 200-500ms */}
</select>
```

**✅ WITH Optimistic Update:**
```jsx
const { list: cases, updateItem } = useOptimisticList(cases);

const handleStatusChange = async (caseId, newStatus) => {
  try {
    await updateItem(
      () => updateCase(caseId, { status: newStatus }),
      caseId,
      { status: newStatus }  // UI updates immediately
    );
    toast.success(`Status updated to ${newStatus}`);
  } catch (err) {
    // If API fails, UI automatically reverts
    toast.error("Update failed");
  }
};

// Render
<select onChange={(e) => handleStatusChange(case.id, e.target.value)}>
  {/* Dropdown updates instantly! */}
</select>
```

---

## Implementation Checklist

### Step 1: Import Hook
```jsx
import { useOptimisticList } from "../hooks/useOptimisticUpdate";
```

### Step 2: Initialize
```jsx
const { list: cases, updateItem, addItem, removeItem } = useOptimisticList(cases);
```

### Step 3: Replace setState with Optimistic Calls
```jsx
// OLD: await api.call(); fetchData();
// NEW: await updateItem(() => api.call(), id, data);
```

### Step 4: Handle Errors (Auto-Reverts)
```jsx
try {
  await updateItem(...);
} catch (err) {
  // State already reverted by React
  toast.error(err.message);
}
```

---

## Error Handling Pattern

```jsx
const handleUpdate = async (id, data) => {
  try {
    // UI updates immediately with optimistic data
    await updateItem(
      () => api.update(id, data),
      id,
      data
    );
    // Success - show confirmation
    toast.success('Updated!');
    
  } catch (error) {
    // Failure - UI automatically reverts
    // Show error message
    toast.error(error.response?.data?.message || 'Update failed');
    // Optional: Manually fetch fresh data
    // const fresh = await fetchData();
  }
};
```

---

## Pages Ready for Optimization

| Page | Status | Hook |
|------|--------|------|
| CaseManagement | ✅ Done | useOptimisticList |
| UserManagement | ⏳ Next | useOptimisticList |
| Scan | ⏳ Next | useOptimisticToggle |
| AdminPanel | ⏳ Next | useOptimisticForm |
| Reports | ⏳ Next | useOptimisticToggle |

---

## Pro Tips

1. **Combine with debouncing** for rapid updates:
```jsx
const debouncedUpdate = useCallback(
  debounce((id, data) => updateItem(...), 300),
  [updateItem]
);
```

2. **Show pending UI** with isLoading:
```jsx
<span style={{ opacity: isLoading ? 0.6 : 1 }}>
  {status}
</span>
```

3. **Validate before optimistic update**:
```jsx
if (!formState.title) {
  toast.warning('Title required');
  return;
}
await updateItem(...);
```

4. **Sync with server periodically**:
```jsx
useEffect(() => {
  const interval = setInterval(fetchData, 30000); // Sync every 30s
  return () => clearInterval(interval);
}, []);
```

---

## Troubleshooting

**Q: UI doesn't update immediately?**
A: Check you're calling `addOptimistic()` BEFORE the API call

**Q: Why did my change undo?**
A: API error occurred. Check error message and try again.

**Q: Performance still slow?**
A: Check Network tab - could be backend slowness, not frontend

**Q: Can I use multiple optimistic updates at once?**
A: Yes! Each component instance gets its own optimistic state.

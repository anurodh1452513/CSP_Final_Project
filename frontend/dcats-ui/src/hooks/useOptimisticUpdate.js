import { useOptimistic, useCallback, useState } from 'react';

/**
 * Custom hook for optimistic UI updates with React 19's useOptimistic()
 * Provides immediate UI feedback while API calls are pending
 * 
 * Example:
 * const [cases, updateCase] = useOptimisticUpdate(initialCases);
 * 
 * // Usage:
 * await updateCase(
 *   () => api.updateCase(id, data),
 *   { type: 'PATCH', id, payload: data }
 * );
 */
export const useOptimisticUpdate = (initialState) => {
  const [optimisticState, addOptimisticState] = useOptimistic(
    initialState,
    (state, action) => {
      switch (action.type) {
        case 'UPDATE':
          return action.payload;
        case 'ADD':
          return Array.isArray(state) ? [...state, action.payload] : state;
        case 'REMOVE':
          return Array.isArray(state) 
            ? state.filter(item => (item.id || item._id) !== action.id)
            : state;
        case 'PATCH':
          if (Array.isArray(state)) {
            return state.map(item =>
              (item.id || item._id) === action.id
                ? { ...item, ...action.payload }
                : item
            );
          }
          return { ...state, ...action.payload };
        default:
          return state;
      }
    }
  );

  const optimisticUpdate = useCallback((updateFn, action) => {
    // Immediately update UI
    addOptimisticState(action);
    
    // Execute API call
    return updateFn().catch((error) => {
      // API error - state will revert automatically by React
      throw error;
    });
  }, [addOptimisticState]);

  return [optimisticState, optimisticUpdate, false];
};

/**
 * Advanced hook for list-based optimistic updates
 * Handles add, update, delete operations with immediate UI feedback
 * 
 * Example:
 * const { list, addItem, updateItem, removeItem } = useOptimisticList(initialCases);
 * 
 * // Add item
 * await addItem(
 *   () => api.createCase(newCase),
 *   { id: tempId, ...newCase }
 * );
 * 
 * // Update item
 * await updateItem(
 *   () => api.updateCase(caseId, { status: 'Closed' }),
 *   caseId,
 *   { status: 'Closed' }
 * );
 * 
 * // Remove item
 * await removeItem(
 *   () => api.deleteCase(caseId),
 *   caseId
 * );
 */
export const useOptimisticList = (initialList) => {
  const [optimisticList, addOptimistic] = useOptimistic(initialList, (list, action) => {
    switch (action.type) {
      case 'ADD':
        return [...list, action.payload];
      case 'PATCH':
        return list.map(item =>
          (item.id || item._id) === action.id
            ? { ...item, ...action.payload }
            : item
        );
      case 'REMOVE':
        return list.filter(item => (item.id || item._id) !== action.id);
      default:
        return list;
    }
  });

  const addItem = useCallback((asyncFn, newItem) => {
    addOptimistic({ type: 'ADD', payload: newItem });
    return asyncFn().catch((error) => {
      throw error;
    });
  }, [addOptimistic]);

  const updateItem = useCallback((asyncFn, itemId, updates) => {
    addOptimistic({ type: 'PATCH', id: itemId, payload: updates });
    return asyncFn().catch((error) => {
      throw error;
    });
  }, [addOptimistic]);

  const removeItem = useCallback((asyncFn, itemId) => {
    addOptimistic({ type: 'REMOVE', id: itemId });
    return asyncFn().catch((error) => {
      throw error;
    });
  }, [addOptimistic]);

  return {
    list: optimisticList,
    addItem,
    updateItem,
    removeItem
  };
};

/**
 * Hook for optimistic form submissions
 * Handles form state and API calls with immediate feedback
 * 
 * Example:
 * const { formState, setFormState, submitForm, isPending } = useOptimisticForm(
 *   { email: '', name: '' },
 *   () => toast.success('User updated!')
 * );
 * 
 * // Handle submit
 * await submitForm(() => api.updateUser(formState));
 */
export const useOptimisticForm = (initialFormState, onSuccess) => {
  const [isPending, setIsPending] = useState(false);
  const [formState, setFormState] = useState(initialFormState);

  const submitForm = useCallback(async (asyncFn) => {
    setIsPending(true);
    try {
      await asyncFn();
      setFormState(initialFormState);
      onSuccess?.();
    } catch (error) {
      throw error;
    } finally {
      setIsPending(false);
    }
  }, [setFormState, initialFormState, onSuccess]);

  return {
    formState,
    setFormState,
    submitForm,
    isPending
  };
};

/**
 * Hook for optimistic status toggles (e.g., approve/reject buttons)
 * Perfect for quick action buttons that need immediate feedback
 * 
 * Example:
 * const { toggleStatus, isLoading } = useOptimisticToggle(
 *   { status: 'pending' },
 *   async (val) => api.updateStatus(val)
 * );
 * 
 * // Toggle and call API
 * await toggleStatus('approved');
 */
export const useOptimisticToggle = (initialValue, apiCall) => {
  const [value, setValue] = useOptimistic(initialValue);
  const [isLoading, setIsLoading] = useState(false);

  const toggleStatus = useCallback(async (newValue) => {
    setIsLoading(true);
    setValue(newValue);
    try {
      await apiCall(newValue);
    } catch (error) {
      // UI reverts automatically; you could also manually restore here
      throw error;
    } finally {
      setIsLoading(false);
    }
  }, [setValue, apiCall]);

  return {
    value,
    toggleStatus,
    isLoading
  };
};


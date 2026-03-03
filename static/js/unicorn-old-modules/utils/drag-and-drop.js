// 🦄 UNICORN DRAG & DROP - Drag and Drop Utility
// Simplified drag & drop helpers (most logic is in useMedia)

/**
 * DragDropManager - Simple manager for drag & drop state
 */
export class DragDropManager {
    constructor() {
        this.draggedIndex = null;
        this.dragOverIndex = null;
    }
    
    /**
     * Reorder array by moving item from one index to another
     * @param {Array} array - Array to reorder
     * @param {number} fromIndex - Source index
     * @param {number} toIndex - Destination index
     * @returns {Array} New reordered array
     */
    reorderArray(array, fromIndex, toIndex) {
        const newArray = [...array];
        const [item] = newArray.splice(fromIndex, 1);
        newArray.splice(toIndex, 0, item);
        return newArray;
    }
    
    /**
     * Reset drag state
     */
    reset() {
        this.draggedIndex = null;
        this.dragOverIndex = null;
    }
}

export default DragDropManager;


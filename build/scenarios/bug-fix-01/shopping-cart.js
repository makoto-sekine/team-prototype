
// ショッピングカートのJavaScriptコード
// このコードにはいくつかのバグが含まれています

class ShoppingCart {
  constructor() {
    this.items = [];
    this.total = 0;
  }

  addItem(product, quantity) {
    // バグ1: quantityの型チェックが不十分
    const item = {
      id: product.id,
      name: product.name,
      price: product.price,
      quantity: quantity,
      subtotal: product.price * quantity
    };
    
    this.items.push(item);
    this.updateTotal();
  }

  removeItem(productId) {
    // バグ2: 存在しないアイテムを削除しようとしたときの処理が不適切
    const index = this.items.findIndex(item => item.id === productId);
    this.items.splice(index, 1);
    this.updateTotal();
  }

  updateQuantity(productId, newQuantity) {
    // バグ3: 数量が0以下の場合の処理が不適切
    const item = this.items.find(item => item.id === productId);
    item.quantity = newQuantity;
    item.subtotal = item.price * newQuantity;
    this.updateTotal();
  }

  updateTotal() {
    // バグ4: 合計計算にエラーがある
    this.total = this.items.reduce((sum, item) => sum + item.subtotal, 0);
  }

  applyDiscount(percentage) {
    // バグ5: パーセンテージの計算が間違っている
    this.total = this.total * (percentage / 100);
  }

  getTotal() {
    return this.total;
  }
}

// バグ6: イベントリスナーの設定に問題がある
document.addEventListener('DOMContentLoaded', function() {
  const cart = new ShoppingCart();
  
  document.getElementById('add-button').addEventListener('click', function() {
    const productId = document.getElementById('product-id').value;
    const quantity = document.getElementById('quantity').value;
    
    // バグ7: 商品データの取得でエラーが発生する可能性
    const product = getProductById(productId);
    cart.addItem(product, quantity);
    updateDisplay();
  });
});

function getProductById(id) {
  // 模擬的な商品データ
  const products = {
    '1': { id: '1', name: 'ノートPC', price: 80000 },
    '2': { id: '2', name: 'マウス', price: 2000 },
    '3': { id: '3', name: 'キーボード', price: 5000 }
  };
  
  return products[id];
}

function updateDisplay() {
  // 表示更新のロジック（実装は省略）
  console.log('カート表示を更新しました');
}

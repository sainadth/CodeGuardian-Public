// Sample JavaScript with intentional issues
var password = "hardcoded123";  // Security issue
var userInput = document.getElementById("input").value;
eval(userInput);  // Critical security issue

function complexFunction(a, b, c, d, e) {
  if (a > 0) {
    if (b > 0) {
      if (c > 0) {
        if (d > 0) {
          if (e > 0) {
            console.log("Too deep!");  // High complexity
          }
        }
      }
    }
  }
  return a + b + c + d + e;
}

// Unused variable
var unusedVar = "never used";

// SQL injection vulnerability
function getUserData(userId) {
  var query = "SELECT * FROM users WHERE id = " + userId;
  return query;
}

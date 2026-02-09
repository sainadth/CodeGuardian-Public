// Test file with intentional issues for multi-language testing

const password = "admin123";    // hardcoded secret
const API_KEY = "sk-abc123xyz"; // hardcoded API key

function processData(input) {
    eval(input); // dangerous eval
    
    var x = 10; // should use let/const
    var y = 20;
    
    console.log("Debug output: " + password); // console.log in prod
    
    // SQL injection risk
    const query = "SELECT * FROM users WHERE name = '" + input + "'";
    
    // XSS risk  
    document.innerHTML = input;
    
    // String concatenation in loop (perf)
    let result = "";
    for (let i = 0; i < 1000; i++) {
        result += "item" + i;
    }
    
    // TODO: security - fix auth bypass
    
    return result;
}

function duplicateFunction(a, b) {
    return a + b;
}

function duplicateFunction2(a, b) {
    return a + b;
}

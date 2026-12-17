from flask import Flask, jsonify, request
employees = {}  #to store emp details
app = Flask(__name__)

@app.route('/', methods=['GET'])
def home():
    return jsonify({"status": "success", "message": "Shyam"})

@app.route('/emp/create', methods=['POST'])
def empcreate():
    data = request.get_json()
    print(data, 'client data')

    emp_id = data['Empid']
    emp_name = data['Name']
    emp_salary = data['Salary']
    emp_role = data['Role']

    if emp_id not in employees:
        employees[emp_id] = {
            'Emp_Name': emp_name,
            'Emp_Salary': emp_salary,
            'Emp_Role': emp_role
        }
        return jsonify({
            "status": "success",
            "message": "Employee created successfully",
            "empdata": employees
        }), 200
    else:
        return jsonify({"status": "success", "message": "user already existed"}), 201

if __name__ == '__main__':
    app.run()
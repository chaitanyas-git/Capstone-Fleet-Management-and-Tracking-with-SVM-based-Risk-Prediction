import sys
import os
import numpy as np
import pandas as pd
from sklearn import svm
from sklearn.preprocessing import MinMaxScaler
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
import seaborn as sns
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report


def run_risk_classification():
    from main import app, db, Vehicle, Driver
    with app.app_context():
        # === Load Data ===
        vehicles = Vehicle.query.all()
        data = []
        for v in vehicles:
            if v.driver:
                data.append({
                    'driver_id': v.driver.driver_id,
                    'driver_name': v.driver.driver_name,
                    'vehicle_id': v.vehicle_id,
                    'vehicle_number': v.vehicle_number,
                    'distance': v.total_distance_monthly or 0,
                    'ha': v.total_ha or 0,
                    'hb': v.total_hb or 0,
                    'hc': v.total_hc or 0,
                    'score': v.monthly_safety_score or 0
                })
        df = pd.DataFrame(data)

        # === DRIVER CLASSIFICATION ===
        driver_df = df.groupby(['driver_id', 'driver_name']).agg({
            'distance': 'sum',
            'ha': 'sum',
            'hb': 'sum',
            'hc': 'sum',
            'score': 'mean'
        }).reset_index()

        driver_df['harsh_total'] = driver_df['ha'] + driver_df['hb'] + driver_df['hc']
        harsh_mean = driver_df['harsh_total'].mean()
        y = (driver_df['harsh_total'] > harsh_mean).astype(int)

        scaler = MinMaxScaler()
        X = scaler.fit_transform(driver_df[['ha', 'hb', 'hc', 'score']])

        clf_driver = svm.SVC(kernel='rbf', gamma='scale')
        clf_driver.fit(X, y)
        driver_df['risk_label'] = clf_driver.predict(X)

        # Update DB
        for _, row in driver_df.iterrows():
            driver = Driver.query.get(row['driver_id'])
            if driver:
                driver.risk_label = int(row['risk_label'])
        db.session.commit()

        safe_drivers = driver_df[driver_df['risk_label'] == 0].to_dict(orient='records')
        risky_drivers = driver_df[driver_df['risk_label'] == 1].to_dict(orient='records')

        # === VEHICLE CLASSIFICATION ===
        vehicle_df = df[['vehicle_id', 'vehicle_number', 'distance', 'ha', 'hb', 'hc', 'score']].copy()
        vehicle_df['harsh_total'] = vehicle_df['ha'] + vehicle_df['hb'] + vehicle_df['hc']
        harsh_mean_v = vehicle_df['harsh_total'].mean()
        y_v = (vehicle_df['harsh_total'] > harsh_mean_v).astype(int)

        X_v = scaler.fit_transform(vehicle_df[['ha', 'hb', 'hc', 'score']])
        clf_vehicle = svm.SVC(kernel='rbf', gamma='scale')
        clf_vehicle.fit(X_v, y_v)
        vehicle_df['maint_label'] = clf_vehicle.predict(X_v)

        # Update DB
        for _, row in vehicle_df.iterrows():
            vehicle = Vehicle.query.get(row['vehicle_id'])
            if vehicle:
                vehicle.maint_label = int(row['maint_label'])
        db.session.commit()

        best_vehicles = vehicle_df[vehicle_df['maint_label'] == 0].to_dict(orient='records')
        maintenance_vehicles = vehicle_df[vehicle_df['maint_label'] == 1].to_dict(orient='records')

        return {
            'safe_drivers': safe_drivers,
            'risky_drivers': risky_drivers,
            'best_vehicles': best_vehicles,
            'maintenance_vehicles': maintenance_vehicles
        }




# # RBF KERNEL
# # Set up correct import path
# sys.path.append(os.path.abspath(os.path.dirname(__file__)))
#
# # Import your Flask app and db
# from main import app, db
# from main import Vehicle, Driver
#
# with app.app_context():
#     # --- Load Data ---
#     vehicles = Vehicle.query.all()
#
#     # --- Prepare DataFrame ---
#     data = []
#     for v in vehicles:
#         if v.driver:
#             data.append({
#                 'driver_id': v.driver.driver_id,
#                 'driver_name': v.driver.driver_name,
#                 'vehicle_id': v.vehicle_id,
#                 'vehicle_number': v.vehicle_number,
#                 'distance': v.total_distance_monthly or 0,
#                 'ha': v.total_ha or 0,
#                 'hb': v.total_hb or 0,
#                 'hc': v.total_hc or 0,
#                 'score': v.monthly_safety_score or 0
#             })
#
#     df = pd.DataFrame(data)
#
#     # --- SVM: Risky vs Safe Drivers ---
#     driver_df = df.groupby(['driver_id', 'driver_name']).agg({
#         'distance': 'sum',
#         'ha': 'sum',
#         'hb': 'sum',
#         'hc': 'sum',
#         'score': 'mean'
#     }).reset_index()
#
#     driver_df['harsh_total'] = driver_df['ha'] + driver_df['hb'] + driver_df['hc']
#     harsh_mean = driver_df['harsh_total'].mean()
#     y = (driver_df['harsh_total'] > harsh_mean).astype(int)
#
#     scaler = MinMaxScaler()
#     X = scaler.fit_transform(driver_df[['ha', 'hb', 'hc', 'score']])
#
#     clf_driver = svm.SVC(kernel='rbf', gamma='scale')
#     clf_driver.fit(X, y)
#     driver_df['risk_label'] = clf_driver.predict(X)
#
#     print("\n🔴 Riskiest Drivers:")
#     print(driver_df[driver_df['risk_label'] == 1][['driver_name', 'ha', 'hb', 'hc', 'score']])
#     print("\n🟢 Safest Drivers:")
#     print(driver_df[driver_df['risk_label'] == 0][['driver_name', 'ha', 'hb', 'hc', 'score']])
#
#     # --- PCA and Plotting for Drivers ---
#     pca = PCA(n_components=2)
#     X_pca = pca.fit_transform(X)
#
#     # >>> ADDED: Driver decision boundary in PCA space
#     h = .02
#     x_min, x_max = X_pca[:, 0].min() - 1, X_pca[:, 0].max() + 1
#     y_min, y_max = X_pca[:, 1].min() - 1, X_pca[:, 1].max() + 1
#     xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
#                          np.arange(y_min, y_max, h))
#     grid = np.c_[xx.ravel(), yy.ravel()]
#     grid_original = pca.inverse_transform(grid)
#     Z = clf_driver.decision_function(grid_original)
#     Z = Z.reshape(xx.shape)
#
#     plt.figure(figsize=(8, 6))
#     plt.contourf(xx, yy, Z, levels=[Z.min(), 0, Z.max()], colors=['#ffcccc', '#ccffcc'], alpha=0.4)
#     plt.contour(xx, yy, Z, levels=[0], colors='black', linewidths=2)
#     plt.scatter(X_pca[y == 0][:, 0], X_pca[y == 0][:, 1], c='green', label='Safe Drivers')
#     plt.scatter(X_pca[y == 1][:, 0], X_pca[y == 1][:, 1], c='red', label='Risky Drivers')
#     plt.title("Driver Risk Classification with SVM Hyperplane (PCA)")
#     plt.xlabel("PCA Component 1")
#     plt.ylabel("PCA Component 2")
#     plt.legend()
#     plt.grid(True)
#     plt.show()
#
#     # --- SVM: Maintenance-Prone vs Best Condition Vehicles ---
#     vehicle_df = df[['vehicle_id', 'vehicle_number', 'distance', 'ha', 'hb', 'hc', 'score']].copy()
#     vehicle_df['harsh_total'] = vehicle_df['ha'] + vehicle_df['hb'] + vehicle_df['hc']
#     harsh_mean_v = vehicle_df['harsh_total'].mean()
#     y_v = (vehicle_df['harsh_total'] > harsh_mean_v).astype(int)
#
#     X_v = scaler.fit_transform(vehicle_df[['ha', 'hb', 'hc', 'score']])
#     clf_vehicle = svm.SVC(kernel='rbf', gamma='scale')
#     clf_vehicle.fit(X_v, y_v)
#     vehicle_df['maint_label'] = clf_vehicle.predict(X_v)
#
#     print("\n🔧 Most Maintenance-Prone Vehicles:")
#     print(vehicle_df[vehicle_df['maint_label'] == 1][['vehicle_number', 'ha', 'hb', 'hc', 'score']])
#     print("\n🚗 Best Condition Vehicles:")
#     print(vehicle_df[vehicle_df['maint_label'] == 0][['vehicle_number', 'ha', 'hb', 'hc', 'score']])
#
#     # --- PCA and Plotting for Vehicles ---
#     X_v_pca = pca.fit_transform(X_v)
#
#     # >>> ADDED: Vehicle decision boundary in PCA space
#     h = .02
#     x_min, x_max = X_v_pca[:, 0].min() - 1, X_v_pca[:, 0].max() + 1
#     y_min, y_max = X_v_pca[:, 1].min() - 1, X_v_pca[:, 1].max() + 1
#     xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
#                          np.arange(y_min, y_max, h))
#     grid = np.c_[xx.ravel(), yy.ravel()]
#     grid_original = pca.inverse_transform(grid)
#     Z = clf_vehicle.decision_function(grid_original)
#     Z = Z.reshape(xx.shape)
#
#     plt.figure(figsize=(8, 6))
#     plt.contourf(xx, yy, Z, levels=[Z.min(), 0, Z.max()], colors=['#ccccff', '#fff5cc'], alpha=0.4)
#     plt.contour(xx, yy, Z, levels=[0], colors='black', linewidths=2)
#     plt.scatter(X_v_pca[y_v == 0][:, 0], X_v_pca[y_v == 0][:, 1], c='blue', label='Best Condition')
#     plt.scatter(X_v_pca[y_v == 1][:, 0], X_v_pca[y_v == 1][:, 1], c='orange', label='Maintenance Prone')
#     plt.title("Vehicle Maintenance Classification with SVM Hyperplane (PCA)")
#     plt.xlabel("PCA Component 1")
#     plt.ylabel("PCA Component 2")
#     plt.legend()
#     plt.grid(True)
#     plt.show()

#
# #LINEAR KERNEL
# # Set up correct import path
# sys.path.append(os.path.abspath(os.path.dirname(__file__)))
#
# # Import your Flask app and db
# from main import app, db
# from main import Vehicle, Driver
#
# with app.app_context():
#     # --- Load Data ---
#     vehicles = Vehicle.query.all()
#
#     # --- Prepare DataFrame ---
#     data = []
#     for v in vehicles:
#         if v.driver:
#             data.append({
#                 'driver_id': v.driver.driver_id,
#                 'driver_name': v.driver.driver_name,
#                 'vehicle_id': v.vehicle_id,
#                 'vehicle_number': v.vehicle_number,
#                 'distance': v.total_distance_monthly or 0,
#                 'ha': v.total_ha or 0,
#                 'hb': v.total_hb or 0,
#                 'hc': v.total_hc or 0,
#                 'score': v.monthly_safety_score or 0
#             })
#
#     df = pd.DataFrame(data)
#
#     # ---------------- Driver Classification ----------------
#     driver_df = df.groupby(['driver_id', 'driver_name']).agg({
#         'distance': 'sum',
#         'ha': 'sum',
#         'hb': 'sum',
#         'hc': 'sum',
#         'score': 'mean'
#     }).reset_index()
#
#     driver_df['harsh_total'] = driver_df['ha'] + driver_df['hb'] + driver_df['hc']
#     harsh_mean = driver_df['harsh_total'].mean()
#     y = (driver_df['harsh_total'] > harsh_mean).astype(int)
#
#     scaler = MinMaxScaler()
#     X = scaler.fit_transform(driver_df[['ha', 'hb', 'hc', 'score']])
#
#     clf_driver = svm.SVC(kernel='linear')
#     clf_driver.fit(X, y)
#     driver_df['risk_label'] = clf_driver.predict(X)
#
#     print("\n🔴 Riskiest Drivers:")
#     print(driver_df[driver_df['risk_label'] == 1][['driver_name', 'ha', 'hb', 'hc', 'score']])
#     print("\n🟢 Safest Drivers:")
#     print(driver_df[driver_df['risk_label'] == 0][['driver_name', 'ha', 'hb', 'hc', 'score']])
#
#     # --- PCA and Visualization for Drivers ---
#     pca = PCA(n_components=2)
#     X_pca = pca.fit_transform(X)
#
#     # Project coefficients into PCA space
#     w = clf_driver.coef_[0]
#     b = clf_driver.intercept_[0]
#     w_pca = pca.transform([w])[0]
#     x_vals = np.linspace(X_pca[:, 0].min(), X_pca[:, 0].max(), 100)
#     y_vals = -(w_pca[0] * x_vals + b) / w_pca[1]
#
#     plt.figure(figsize=(8, 6))
#     plt.scatter(X_pca[y == 0][:, 0], X_pca[y == 0][:, 1], c='green', label='Safe Drivers')
#     plt.scatter(X_pca[y == 1][:, 0], X_pca[y == 1][:, 1], c='red', label='Risky Drivers')
#     plt.plot(x_vals, y_vals, 'k--', linewidth=2, label='Linear Hyperplane')
#     plt.title("Driver Risk Classification (Linear SVM)")
#     plt.xlabel("PCA Component 1")
#     plt.ylabel("PCA Component 2")
#     plt.legend()
#     plt.grid(True)
#     plt.show()
#
#     # ---------------- Vehicle Classification ----------------
#     vehicle_df = df[['vehicle_id', 'vehicle_number', 'distance', 'ha', 'hb', 'hc', 'score']].copy()
#     vehicle_df['harsh_total'] = vehicle_df['ha'] + vehicle_df['hb'] + vehicle_df['hc']
#     harsh_mean_v = vehicle_df['harsh_total'].mean()
#     y_v = (vehicle_df['harsh_total'] > harsh_mean_v).astype(int)
#
#     X_v = scaler.fit_transform(vehicle_df[['ha', 'hb', 'hc', 'score']])
#
#     clf_vehicle = svm.SVC(kernel='linear')
#     clf_vehicle.fit(X_v, y_v)
#     vehicle_df['maint_label'] = clf_vehicle.predict(X_v)
#
#     print("\n🔧 Most Maintenance-Prone Vehicles:")
#     print(vehicle_df[vehicle_df['maint_label'] == 1][['vehicle_number', 'ha', 'hb', 'hc', 'score']])
#     print("\n🚗 Best Condition Vehicles:")
#     print(vehicle_df[vehicle_df['maint_label'] == 0][['vehicle_number', 'ha', 'hb', 'hc', 'score']])
#
#     # --- PCA and Visualization for Vehicles ---
#     X_v_pca = pca.fit_transform(X_v)
#
#     w_v = clf_vehicle.coef_[0]
#     b_v = clf_vehicle.intercept_[0]
#     w_v_pca = pca.transform([w_v])[0]
#     x_vals_v = np.linspace(X_v_pca[:, 0].min(), X_v_pca[:, 0].max(), 100)
#     y_vals_v = -(w_v_pca[0] * x_vals_v + b_v) / w_v_pca[1]
#
#     plt.figure(figsize=(8, 6))
#     plt.scatter(X_v_pca[y_v == 0][:, 0], X_v_pca[y_v == 0][:, 1], c='blue', label='Best Condition')
#     plt.scatter(X_v_pca[y_v == 1][:, 0], X_v_pca[y_v == 1][:, 1], c='orange', label='Maintenance-Prone')
#     plt.plot(x_vals_v, y_vals_v, 'k--', linewidth=2, label='Linear Hyperplane')
#     plt.title("Vehicle Maintenance Classification (Linear SVM)")
#     plt.xlabel("PCA Component 1")
#     plt.ylabel("PCA Component 2")
#     plt.legend()
#     plt.grid(True)
#     plt.show()


# #RBF WITH SUPPORT VECTORS
# # Set up correct import path
# sys.path.append(os.path.abspath(os.path.dirname(__file__)))
#
# # Import your Flask app and db
# from main import app, db
# from main import Vehicle, Driver
#
# with app.app_context():
#     # --- Load Data ---
#     vehicles = Vehicle.query.all()
#
#     # --- Prepare DataFrame ---
#     data = []
#     for v in vehicles:
#         if v.driver:
#             data.append({
#                 'driver_id': v.driver.driver_id,
#                 'driver_name': v.driver.driver_name,
#                 'vehicle_id': v.vehicle_id,
#                 'vehicle_number': v.vehicle_number,
#                 'distance': v.total_distance_monthly or 0,
#                 'ha': v.total_ha or 0,
#                 'hb': v.total_hb or 0,
#                 'hc': v.total_hc or 0,
#                 'score': v.monthly_safety_score or 0
#             })
#
#     df = pd.DataFrame(data)
#
#     # ============================
#     # DRIVER RISK CLASSIFICATION
#     # ============================
#
#     driver_df = df.groupby(['driver_id', 'driver_name']).agg({
#         'distance': 'sum',
#         'ha': 'sum',
#         'hb': 'sum',
#         'hc': 'sum',
#         'score': 'mean'
#     }).reset_index()
#
#     driver_df['harsh_total'] = driver_df['ha'] + driver_df['hb'] + driver_df['hc']
#     harsh_mean = driver_df['harsh_total'].mean()
#     y = (driver_df['harsh_total'] > harsh_mean).astype(int)
#
#     scaler = MinMaxScaler()
#     X = scaler.fit_transform(driver_df[['ha', 'hb', 'hc', 'score']])
#
#     clf_driver = svm.SVC(kernel='rbf', gamma='scale')
#     clf_driver.fit(X, y)
#     driver_df['risk_label'] = clf_driver.predict(X)
#
#     print("\n🔴 Riskiest Drivers:")
#     print(driver_df[driver_df['risk_label'] == 1][['driver_name', 'ha', 'hb', 'hc', 'score']])
#     print("\n🟢 Safest Drivers:")
#     print(driver_df[driver_df['risk_label'] == 0][['driver_name', 'ha', 'hb', 'hc', 'score']])
#
#     # --- PCA Visualization ---
#     pca = PCA(n_components=2)
#     X_pca = pca.fit_transform(X)
#
#     h = .02
#     x_min, x_max = X_pca[:, 0].min() - 1, X_pca[:, 0].max() + 1
#     y_min, y_max = X_pca[:, 1].min() - 1, X_pca[:, 1].max() + 1
#     xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
#                          np.arange(y_min, y_max, h))
#     grid = np.c_[xx.ravel(), yy.ravel()]
#     grid_original = pca.inverse_transform(grid)
#     Z = clf_driver.decision_function(grid_original)
#     Z = Z.reshape(xx.shape)
#
#     plt.figure(figsize=(8, 6))
#     plt.contourf(xx, yy, Z, levels=[Z.min(), 0, Z.max()], colors=['#ffcccc', '#ccffcc'], alpha=0.4)
#     plt.contour(xx, yy, Z, levels=[0], colors='black', linewidths=2)
#
#     plt.scatter(X_pca[y == 0][:, 0], X_pca[y == 0][:, 1], c='green', label='Safe Drivers')
#     plt.scatter(X_pca[y == 1][:, 0], X_pca[y == 1][:, 1], c='red', label='Risky Drivers')
#
#     # ✨ Plot support vectors
#     sv_indices = clf_driver.support_
#     plt.scatter(X_pca[sv_indices, 0], X_pca[sv_indices, 1], s=100, edgecolors='black', facecolors='none', marker='X', label='Support Vectors')
#
#     plt.title("Driver Risk Classification with SVM (Support Vectors Highlighted)")
#     plt.xlabel("PCA Component 1")
#     plt.ylabel("PCA Component 2")
#     plt.legend()
#     plt.grid(True)
#     plt.show()
#
#     # ============================
#     # VEHICLE MAINTENANCE CLASSIFICATION
#     # ============================
#
#     vehicle_df = df[['vehicle_id', 'vehicle_number', 'distance', 'ha', 'hb', 'hc', 'score']].copy()
#     vehicle_df['harsh_total'] = vehicle_df['ha'] + vehicle_df['hb'] + vehicle_df['hc']
#     harsh_mean_v = vehicle_df['harsh_total'].mean()
#     y_v = (vehicle_df['harsh_total'] > harsh_mean_v).astype(int)
#
#     X_v = scaler.fit_transform(vehicle_df[['ha', 'hb', 'hc', 'score']])
#     clf_vehicle = svm.SVC(kernel='rbf', gamma='scale')
#     clf_vehicle.fit(X_v, y_v)
#     vehicle_df['maint_label'] = clf_vehicle.predict(X_v)
#
#     print("\n🔧 Most Maintenance-Prone Vehicles:")
#     print(vehicle_df[vehicle_df['maint_label'] == 1][['vehicle_number', 'ha', 'hb', 'hc', 'score']])
#     print("\n🚗 Best Condition Vehicles:")
#     print(vehicle_df[vehicle_df['maint_label'] == 0][['vehicle_number', 'ha', 'hb', 'hc', 'score']])
#
#     X_v_pca = pca.fit_transform(X_v)
#
#     x_min, x_max = X_v_pca[:, 0].min() - 1, X_v_pca[:, 0].max() + 1
#     y_min, y_max = X_v_pca[:, 1].min() - 1, X_v_pca[:, 1].max() + 1
#     xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
#                          np.arange(y_min, y_max, h))
#     grid = np.c_[xx.ravel(), yy.ravel()]
#     grid_original = pca.inverse_transform(grid)
#     Z = clf_vehicle.decision_function(grid_original)
#     Z = Z.reshape(xx.shape)
#
#     plt.figure(figsize=(8, 6))
#     plt.contourf(xx, yy, Z, levels=[Z.min(), 0, Z.max()], colors=['#ccccff', '#fff5cc'], alpha=0.4)
#     plt.contour(xx, yy, Z, levels=[0], colors='black', linewidths=2)
#
#     plt.scatter(X_v_pca[y_v == 0][:, 0], X_v_pca[y_v == 0][:, 1], c='blue', label='Best Condition')
#     plt.scatter(X_v_pca[y_v == 1][:, 0], X_v_pca[y_v == 1][:, 1], c='orange', label='Maintenance Prone')
#
#     # ✨ Plot support vectors
#     sv_indices_v = clf_vehicle.support_
#     plt.scatter(X_v_pca[sv_indices_v, 0], X_v_pca[sv_indices_v, 1], s=100, edgecolors='black', facecolors='none', marker='X', label='Support Vectors')
#
#     plt.title("Vehicle Maintenance Classification with SVM (Support Vectors Highlighted)")
#     plt.xlabel("PCA Component 1")
#     plt.ylabel("PCA Component 2")
#     plt.legend()
#     plt.grid(True)
#     plt.show()


# #POLYNOMIAL KERNEL
# # Set up correct import path
# sys.path.append(os.path.abspath(os.path.dirname(__file__)))
#
# # Import your Flask app and db
# from main import app, db
# from main import Vehicle, Driver
#
# with app.app_context():
#     # --- Load Data ---
#     vehicles = Vehicle.query.all()
#
#     # --- Prepare DataFrame ---
#     data = []
#     for v in vehicles:
#         if v.driver:
#             data.append({
#                 'driver_id': v.driver.driver_id,
#                 'driver_name': v.driver.driver_name,
#                 'vehicle_id': v.vehicle_id,
#                 'vehicle_number': v.vehicle_number,
#                 'distance': v.total_distance_monthly or 0,
#                 'ha': v.total_ha or 0,
#                 'hb': v.total_hb or 0,
#                 'hc': v.total_hc or 0,
#                 'score': v.monthly_safety_score or 0
#             })
#
#     df = pd.DataFrame(data)
#
#     # ============================
#     # DRIVER RISK CLASSIFICATION
#     # ============================
#
#     driver_df = df.groupby(['driver_id', 'driver_name']).agg({
#         'distance': 'sum',
#         'ha': 'sum',
#         'hb': 'sum',
#         'hc': 'sum',
#         'score': 'mean'
#     }).reset_index()
#
#     driver_df['harsh_total'] = driver_df['ha'] + driver_df['hb'] + driver_df['hc']
#     harsh_mean = driver_df['harsh_total'].mean()
#     y = (driver_df['harsh_total'] > harsh_mean).astype(int)
#
#     scaler = MinMaxScaler()
#     X = scaler.fit_transform(driver_df[['ha', 'hb', 'hc', 'score']])
#
#     clf_driver = svm.SVC(kernel='poly', degree=3, gamma='scale')  # Polynomial kernel
#     clf_driver.fit(X, y)
#     driver_df['risk_label'] = clf_driver.predict(X)
#
#     print("\n🔴 Riskiest Drivers:")
#     print(driver_df[driver_df['risk_label'] == 1][['driver_name', 'ha', 'hb', 'hc', 'score']])
#     print("\n🟢 Safest Drivers:")
#     print(driver_df[driver_df['risk_label'] == 0][['driver_name', 'ha', 'hb', 'hc', 'score']])
#
#     # --- PCA Visualization ---
#     pca = PCA(n_components=2)
#     X_pca = pca.fit_transform(X)
#
#     h = .02
#     x_min, x_max = X_pca[:, 0].min() - 1, X_pca[:, 0].max() + 1
#     y_min, y_max = X_pca[:, 1].min() - 1, X_pca[:, 1].max() + 1
#     xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
#                          np.arange(y_min, y_max, h))
#     grid = np.c_[xx.ravel(), yy.ravel()]
#     grid_original = pca.inverse_transform(grid)
#     Z = clf_driver.decision_function(grid_original)
#     Z = Z.reshape(xx.shape)
#
#     plt.figure(figsize=(8, 6))
#     plt.contourf(xx, yy, Z, levels=[Z.min(), 0, Z.max()], colors=['#ffcccc', '#ccffcc'], alpha=0.4)
#     plt.contour(xx, yy, Z, levels=[0], colors='black', linewidths=2)
#
#     plt.scatter(X_pca[y == 0][:, 0], X_pca[y == 0][:, 1], c='green', label='Safe Drivers')
#     plt.scatter(X_pca[y == 1][:, 0], X_pca[y == 1][:, 1], c='red', label='Risky Drivers')
#
#     sv_indices = clf_driver.support_
#     plt.scatter(X_pca[sv_indices, 0], X_pca[sv_indices, 1], s=100, edgecolors='black', facecolors='none', marker='X', label='Support Vectors')
#
#     plt.title("Driver Risk Classification with SVM (Polynomial Kernel)")
#     plt.xlabel("PCA Component 1")
#     plt.ylabel("PCA Component 2")
#     plt.legend()
#     plt.grid(True)
#     plt.show()
#
#     # ============================
#     # VEHICLE MAINTENANCE CLASSIFICATION
#     # ============================
#
#     vehicle_df = df[['vehicle_id', 'vehicle_number', 'distance', 'ha', 'hb', 'hc', 'score']].copy()
#     vehicle_df['harsh_total'] = vehicle_df['ha'] + vehicle_df['hb'] + vehicle_df['hc']
#     harsh_mean_v = vehicle_df['harsh_total'].mean()
#     y_v = (vehicle_df['harsh_total'] > harsh_mean_v).astype(int)
#
#     X_v = scaler.fit_transform(vehicle_df[['ha', 'hb', 'hc', 'score']])
#     clf_vehicle = svm.SVC(kernel='poly', degree=3, gamma='scale')
#     clf_vehicle.fit(X_v, y_v)
#     vehicle_df['maint_label'] = clf_vehicle.predict(X_v)
#
#     print("\n🔧 Most Maintenance-Prone Vehicles:")
#     print(vehicle_df[vehicle_df['maint_label'] == 1][['vehicle_number', 'ha', 'hb', 'hc', 'score']])
#     print("\n🚗 Best Condition Vehicles:")
#     print(vehicle_df[vehicle_df['maint_label'] == 0][['vehicle_number', 'ha', 'hb', 'hc', 'score']])
#
#     X_v_pca = pca.fit_transform(X_v)
#
#     x_min, x_max = X_v_pca[:, 0].min() - 1, X_v_pca[:, 0].max() + 1
#     y_min, y_max = X_v_pca[:, 1].min() - 1, X_v_pca[:, 1].max() + 1
#     xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
#                          np.arange(y_min, y_max, h))
#     grid = np.c_[xx.ravel(), yy.ravel()]
#     grid_original = pca.inverse_transform(grid)
#     Z = clf_vehicle.decision_function(grid_original)
#     Z = Z.reshape(xx.shape)
#
#     plt.figure(figsize=(8, 6))
#     plt.contourf(xx, yy, Z, levels=[Z.min(), 0, Z.max()], colors=['#ccccff', '#fff5cc'], alpha=0.4)
#     plt.contour(xx, yy, Z, levels=[0], colors='black', linewidths=2)
#
#     plt.scatter(X_v_pca[y_v == 0][:, 0], X_v_pca[y_v == 0][:, 1], c='blue', label='Best Condition')
#     plt.scatter(X_v_pca[y_v == 1][:, 0], X_v_pca[y_v == 1][:, 1], c='orange', label='Maintenance Prone')
#
#     sv_indices_v = clf_vehicle.support_
#     plt.scatter(X_v_pca[sv_indices_v, 0], X_v_pca[sv_indices_v, 1], s=100, edgecolors='black', facecolors='none', marker='X', label='Support Vectors')
#
#     plt.title("Vehicle Maintenance Classification with SVM (Polynomial Kernel)")
#     plt.xlabel("PCA Component 1")
#     plt.ylabel("PCA Component 2")
#     plt.legend()
#     plt.grid(True)
#     plt.show()


# #---New point---
# sys.path.append(os.path.abspath(os.path.dirname(__file__)))
# from main import app, db
# from main import Vehicle, Driver
#
# with app.app_context():
#     # --- Load Data ---
#     vehicles = Vehicle.query.all()
#
#     # --- Prepare DataFrame ---
#     data = []
#     for v in vehicles:
#         if v.driver:
#             data.append({
#                 'driver_id': v.driver.driver_id,
#                 'driver_name': v.driver.driver_name,
#                 'vehicle_id': v.vehicle_id,
#                 'vehicle_number': v.vehicle_number,
#                 'distance': v.total_distance_monthly or 0,
#                 'ha': v.total_ha or 0,
#                 'hb': v.total_hb or 0,
#                 'hc': v.total_hc or 0,
#                 'score': v.monthly_safety_score or 0
#             })
#     df = pd.DataFrame(data)
#
#     # ============================
#     # DRIVER RISK CLASSIFICATION
#     # ============================
#     driver_df = df.groupby(['driver_id', 'driver_name']).agg({
#         'distance': 'sum',
#         'ha': 'sum',
#         'hb': 'sum',
#         'hc': 'sum',
#         'score': 'mean'
#     }).reset_index()
#
#     driver_df['harsh_total'] = driver_df['ha'] + driver_df['hb'] + driver_df['hc']
#     harsh_mean = driver_df['harsh_total'].mean()
#     y = (driver_df['harsh_total'] > harsh_mean).astype(int)
#
#     scaler = MinMaxScaler()
#     X = scaler.fit_transform(driver_df[['ha', 'hb', 'hc', 'score']])
#
#     clf_driver = svm.SVC(kernel='rbf', gamma='scale')
#     clf_driver.fit(X, y)
#     driver_df['risk_label'] = clf_driver.predict(X)
#
#     print("\n🔴 Riskiest Drivers:")
#     print(driver_df[driver_df['risk_label'] == 1][['driver_name', 'ha', 'hb', 'hc', 'score']])
#     print("\n🟢 Safest Drivers:")
#     print(driver_df[driver_df['risk_label'] == 0][['driver_name', 'ha', 'hb', 'hc', 'score']])
#
#     # 📈 Driver Classification Metrics
#     print("\n📈 Driver Classification Metrics:")
#     print(f"Accuracy: {accuracy_score(y, driver_df['risk_label']):.2f}")
#     print("Confusion Matrix:")
#     print(confusion_matrix(y, driver_df['risk_label']))
#     print("Classification Report:")
#     print(classification_report(y, driver_df['risk_label'], target_names=["Safe", "Risky"]))
#     # print("Decision Scores:", clf_driver.decision_function(X))  # Optional
#
#     # --- PCA for Driver Visualization ---
#     pca = PCA(n_components=2)
#     X_pca = pca.fit_transform(X)
#
#     h = .02
#     x_min, x_max = X_pca[:, 0].min() - 1, X_pca[:, 0].max() + 1
#     y_min, y_max = X_pca[:, 1].min() - 1, X_pca[:, 1].max() + 1
#     xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
#                          np.arange(y_min, y_max, h))
#     grid = np.c_[xx.ravel(), yy.ravel()]
#     grid_original = pca.inverse_transform(grid)
#     Z = clf_driver.decision_function(grid_original).reshape(xx.shape)
#
#     plt.figure(figsize=(8, 6))
#     plt.contourf(xx, yy, Z, levels=[Z.min(), 0, Z.max()], colors=['#ffcccc', '#ccffcc'], alpha=0.4)
#     plt.contour(xx, yy, Z, levels=[0], colors='black', linewidths=2)
#     plt.scatter(X_pca[y == 0][:, 0], X_pca[y == 0][:, 1], c='green', label='Safe Drivers')
#     plt.scatter(X_pca[y == 1][:, 0], X_pca[y == 1][:, 1], c='red', label='Risky Drivers')
#     sv_indices = clf_driver.support_
#     plt.scatter(X_pca[sv_indices, 0], X_pca[sv_indices, 1], s=100, edgecolors='black', facecolors='none', marker='X', label='Support Vectors')
#
#    # 👉 NEW DRIVER POINT
#     new_driver_point = {'ha': 17, 'hb': 2, 'hc': 1, 'score': 75}
#     new_driver_array = np.array([[new_driver_point['ha'], new_driver_point['hb'], new_driver_point['hc'], new_driver_point['score']]])
#     new_driver_scaled = scaler.transform(new_driver_array)
#     new_driver_pred = clf_driver.predict(new_driver_scaled)[0]
#     new_driver_pca = pca.transform(new_driver_scaled)
#     print(f"\n🆕 New Driver Prediction: {'Risky' if new_driver_pred == 1 else 'Safe'}")
#     plt.scatter(new_driver_pca[:, 0], new_driver_pca[:, 1], c='black', marker='*', s=200, label='New Driver')
#
#     plt.title("Driver Risk Classification with New Point")
#     plt.xlabel("PCA Component 1")
#     plt.ylabel("PCA Component 2")
#     plt.legend()
#     plt.grid(True)
#     plt.show()
#
#     # ============================
#     # VEHICLE MAINTENANCE CLASSIFICATION
#     # ============================
#     vehicle_df = df[['vehicle_id', 'vehicle_number', 'distance', 'ha', 'hb', 'hc', 'score']].copy()
#     vehicle_df['harsh_total'] = vehicle_df['ha'] + vehicle_df['hb'] + vehicle_df['hc']
#     harsh_mean_v = vehicle_df['harsh_total'].mean()
#     y_v = (vehicle_df['harsh_total'] > harsh_mean_v).astype(int)
#
#     X_v = scaler.fit_transform(vehicle_df[['ha', 'hb', 'hc', 'score']])
#     clf_vehicle = svm.SVC(kernel='rbf', gamma='scale')
#     clf_vehicle.fit(X_v, y_v)
#     vehicle_df['maint_label'] = clf_vehicle.predict(X_v)
#
#     print("\n🔧 Most Maintenance-Prone Vehicles:")
#     print(vehicle_df[vehicle_df['maint_label'] == 1][['vehicle_number', 'ha', 'hb', 'hc', 'score']])
#     print("\n🚗 Best Condition Vehicles:")
#     print(vehicle_df[vehicle_df['maint_label'] == 0][['vehicle_number', 'ha', 'hb', 'hc', 'score']])
#
#     # 📈 Vehicle Classification Metrics
#     print("\n📈 Vehicle Classification Metrics:")
#     print(f"Accuracy: {accuracy_score(y_v, vehicle_df['maint_label']):.2f}")
#     print("Confusion Matrix:")
#     print(confusion_matrix(y_v, vehicle_df['maint_label']))
#     print("Classification Report:")
#     print(classification_report(y_v, vehicle_df['maint_label'], target_names=["Best Condition", "Maintenance Prone"]))
#     # print("Decision Scores:", clf_vehicle.decision_function(X_v))  # Optional
#
#     X_v_pca = pca.fit_transform(X_v)
#     x_min, x_max = X_v_pca[:, 0].min() - 1, X_v_pca[:, 0].max() + 1
#     y_min, y_max = X_v_pca[:, 1].min() - 1, X_v_pca[:, 1].max() + 1
#     xx, yy = np.meshgrid(np.arange(x_min, x_max, h),
#                          np.arange(y_min, y_max, h))
#     grid = np.c_[xx.ravel(), yy.ravel()]
#     grid_original = pca.inverse_transform(grid)
#     Z = clf_vehicle.decision_function(grid_original).reshape(xx.shape)
#
#     plt.figure(figsize=(8, 6))
#     plt.contourf(xx, yy, Z, levels=[Z.min(), 0, Z.max()], colors=['#ccccff', '#fff5cc'], alpha=0.4)
#     plt.contour(xx, yy, Z, levels=[0], colors='black', linewidths=2)
#     plt.scatter(X_v_pca[y_v == 0][:, 0], X_v_pca[y_v == 0][:, 1], c='blue', label='Best Condition')
#     plt.scatter(X_v_pca[y_v == 1][:, 0], X_v_pca[y_v == 1][:, 1], c='orange', label='Maintenance Prone')
#     sv_indices_v = clf_vehicle.support_
#     plt.scatter(X_v_pca[sv_indices_v, 0], X_v_pca[sv_indices_v, 1], s=100, edgecolors='black', facecolors='none', marker='X', label='Support Vectors')
#
#    # 👉 NEW VEHICLE POINT
#     new_vehicle_point = {'ha': 15, 'hb': 6, 'hc': 13, 'score': 72}
#     new_vehicle_array = np.array([[new_vehicle_point['ha'], new_vehicle_point['hb'], new_vehicle_point['hc'], new_vehicle_point['score']]])
#     new_vehicle_scaled = scaler.transform(new_vehicle_array)
#     new_vehicle_pred = clf_vehicle.predict(new_vehicle_scaled)[0]
#     new_vehicle_pca = pca.transform(new_vehicle_scaled)
#     print(f"\n🆕 New Vehicle Prediction: {'Maintenance Prone' if new_vehicle_pred == 1 else 'Good Condition'}")
#     plt.scatter(new_vehicle_pca[:, 0], new_vehicle_pca[:, 1], c='black', marker='*', s=200, label='New Vehicle')
#
#     plt.title("Vehicle Maintenance Classification with New Point")
#     plt.xlabel("PCA Component 1")
#     plt.ylabel("PCA Component 2")
#     plt.legend()
#     plt.grid(True)
#     plt.show()
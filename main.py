import tempfile
import os
from flask import Flask, request, redirect, render_template, url_for, send_file
from skimage import io
import base64
import glob
import numpy as np

app = Flask(__name__, template_folder="templates/")

@app.route("/")
def main():
    return render_template("index.html")

@app.route('/upload', methods=['POST'])
def upload():
    try:
        img_data = request.form.get('myImage').replace("data:image/png;base64,","")
        numero = request.form.get('numero')

        save_dir = os.path.join("digits", str(numero))
        os.makedirs(save_dir, exist_ok=True)

        with tempfile.NamedTemporaryFile(delete = False, mode = "w+b", suffix='.png', dir=save_dir) as fh:
            fh.write(base64.b64decode(img_data))
        
        print(f"Image uploaded with number : {numero}")
    except Exception as err:
        print("Error occurred")
        print(err)

    return redirect("/", code=302)

@app.route('/prepare', methods=['GET'])
def prepare_dataset():
    images = []
    labels = []
    digits = [str(i) for i in range(10)]
    for digit in d:
        folder_path = os.path.join('digits', digit)
        filelist = glob.glob(f'{folder_path}/*.png')
        images_read = io.concatenate_images(io.imread_collection(filelist))
        images_read = images_read[:, :, :, 3]
        labels_read = np.array([int(digit)] * images_read.shape[0])
        images.append(images_read)
        labels.append(labels_read)
    images = np.vstack(images)
    labels = np.concatenate(labels)
    np.save('X.npy', images)
    np.save('y.npy', labels)
    return "OK!"

@app.route('/X.npy', methods=['GET'])
def download_X():
    return send_file('./X.npy')

@app.route('/y.npy', methods=['GET'])
def download_y():
    return send_file('./y.npy')

if __name__ == "__main__":
    digits = [str(i) for i in range(10)]
    base_dir = 'digits'

    for d in digits:
        path = os.path.join(base_dir, d)
        if not os.path.exists(path):
            os.makedirs(path)

    app.run()
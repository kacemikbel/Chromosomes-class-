// Copyright (c) Meta Platforms, Inc. and affiliates.
// All rights reserved.

// This source code is licensed under the license found in the
// LICENSE file in the root directory of this source tree.

import { InferenceSession, Tensor } from "onnxruntime-web";
import React, { useContext, useEffect, useState } from "react";
import "./assets/scss/App.scss";
import { handleImageScale } from "./components/helpers/scaleHelper";
import { modelScaleProps } from "./components/helpers/Interfaces";
import { onnxMaskToImage } from "./components/helpers/maskUtils";
import { modelData } from "./components/helpers/onnxModelAPI";
import Stage from "./components/Stage";
import AppContext from "./components/hooks/createContext";
import * as ort from "onnxruntime-web";
/* @ts-ignore */
import npyjs from "npyjs";

// Define image, embedding and model paths
const IMAGE_PATH =  "/assets/data/S892016O111.png";
const IMAGE_EMBEDDING =  "/assets/data/S892016O111_embedding.npy";
const MODEL_DIR = "/model/sam_onnx_quantized_example.onnx";

const App = () => {
  const {
    clicks: [clicks],
    image: [, setImage],
    maskImg: [, setMaskImg],
  } = useContext(AppContext)!;
  const [model, setModel] = useState<InferenceSession | null>(null); // ONNX model
  const [tensor, setTensor] = useState<Tensor | null>(null); // Image embedding tensor
  const [modelLoaded, setModelLoaded] = useState(false);

  // The ONNX model expects the input to be rescaled to 1024. 
  // The modelScale state variable keeps track of the scale values.
  const [modelScale, setModelScale] = useState<modelScaleProps | null>(null);

  // Initialize the ONNX model. load the image, and load the SAM
  // pre-computed image embedding
  useEffect(() => {
    // Initialize the ONNX model
    const initModel = async () => {
      try {
        if (MODEL_DIR === undefined) return;
        const URL: string = MODEL_DIR;
        const model = await InferenceSession.create(URL);
        setModel(model);
        setModelLoaded(true);
        console.log("Model loaded", model);
      } catch (e) {
        console.log("Model load error", e);
      }
    };
    initModel();

    // Load the image
    const url = new URL(IMAGE_PATH, location.origin);
    loadImage(url);

    // Load the Segment Anything pre-computed embedding
    Promise.resolve(loadNpyTensor(IMAGE_EMBEDDING, "float32")).then(
      (embedding) => setTensor(embedding)
    );
  }, []);

  const loadImage = async (url: URL) => {
    try {
      const img = new Image();
      img.src = url.href;
      img.onload = () => {
        const { height, width, samScale } = handleImageScale(img);
        setModelScale({
          height: height,
          width: width,
          samScale: samScale,
        });
        img.width = width;
        img.height = height;
        setImage(img);
        console.log("Image loaded", img);
      };
      img.onerror = (e) => {
        console.log("Image load error", e);
      };
    } catch (error) {
      console.log("Image load error", error);
    }
  };

  // Decode a Numpy file into a tensor. 
  const loadNpyTensor = async (tensorFile: string, dType: string) => {
    let npLoader = new npyjs();
    try {
      const npArray = await npLoader.load(tensorFile);
      const tensor = new ort.Tensor('float32', npArray.data, npArray.shape);
      console.log("Embedding loaded", tensor);
      return tensor;
    } catch (e) {
      console.log("Embedding load error", e);
      return null;
    }
  };

  // Run the ONNX model every time clicks has changed
  useEffect(() => {
    console.log('useEffect clicks:', clicks);
    runONNX();
  }, [clicks]);

  const runONNX = async () => {
    try {
      if (
        model === null ||
        clicks === null ||
        tensor === null ||
        modelScale === null
      ) {
        console.log("runONNX: missing input", { model, clicks, tensor, modelScale });
        return;
      }
      console.log('runONNX called', { model, clicks, tensor, modelScale });
      // Preapre the model input in the correct format for SAM. 
      // The modelData function is from onnxModelAPI.tsx.
      const feeds = modelData({
        clicks,
        tensor,
        modelScale,
      });
      if (feeds === undefined) return;
      // Run the SAM ONNX model with the feeds returned from modelData()
      const results = await model.run(feeds);
      const output = results[model.outputNames[0]];
      // The predicted mask returned from the ONNX model is an array which is 
      // rendered as an HTML image using onnxMaskToImage() from maskUtils.tsx.
      setMaskImg(onnxMaskToImage(output.data, output.dims[2], output.dims[3]));
      console.log('Mask updated');
    } catch (e) {
      console.log(e);
    }
  };

  return modelLoaded ? <Stage /> : <div style={{color: 'white', textAlign: 'center', marginTop: '2em'}}>Loading model, please wait...</div>;
};

export default App;

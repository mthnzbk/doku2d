#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <limits.h>
#include "doku2d_pack_key.h"

#ifdef _WIN32
#include <windows.h>
#include <bcrypt.h>
#else
#include <openssl/evp.h>
#endif

#define KEY_SIZE 32
#define NONCE_SIZE 12
#define TAG_SIZE 16
#define GCM_OVERHEAD (NONCE_SIZE + TAG_SIZE)
#define WRAPPED_KEY_SIZE (KEY_SIZE + GCM_OVERHEAD)

static void wipe(unsigned char *data, size_t size) {
    volatile unsigned char *bytes = data;
    while (size--) *bytes++ = 0;
}

// Each record stores a nonce, then ciphertext, then the authentication tag.
static int decrypt(const unsigned char *key, const unsigned char *record,
                   int size, const unsigned char *aad, int aad_size, unsigned char *output) {
    const int length = size - GCM_OVERHEAD;
    const unsigned char *ciphertext = record + NONCE_SIZE;
#ifdef _WIN32
    BCRYPT_ALG_HANDLE algorithm = NULL;
    BCRYPT_KEY_HANDLE handle = NULL;
    BCRYPT_AUTHENTICATED_CIPHER_MODE_INFO mode;
    ULONG written = 0;
    int ok = 0;
    BCRYPT_INIT_AUTH_MODE_INFO(mode);
    mode.pbNonce = (PUCHAR)record;
    mode.cbNonce = NONCE_SIZE;
    mode.pbTag = (PUCHAR)(ciphertext + length);
    mode.cbTag = TAG_SIZE;
    mode.pbAuthData = (PUCHAR)aad;
    mode.cbAuthData = (ULONG)aad_size;
    if (BCryptOpenAlgorithmProvider(&algorithm, BCRYPT_AES_ALGORITHM, NULL, 0) >= 0 &&
        BCryptSetProperty(algorithm, BCRYPT_CHAINING_MODE, (PUCHAR)BCRYPT_CHAIN_MODE_GCM,
                          sizeof(BCRYPT_CHAIN_MODE_GCM), 0) >= 0 &&
        BCryptGenerateSymmetricKey(algorithm, &handle, NULL, 0, (PUCHAR)key, KEY_SIZE, 0) >= 0) {
        ok = BCryptDecrypt(handle, (PUCHAR)ciphertext, (ULONG)length, &mode, NULL, 0,
                           output, (ULONG)length, &written, 0) >= 0 && written == (ULONG)length;
    }
    if (handle) BCryptDestroyKey(handle);
    if (algorithm) BCryptCloseAlgorithmProvider(algorithm, 0);
    return ok;
#else
    EVP_CIPHER_CTX *ctx = EVP_CIPHER_CTX_new();
    int written, tail;
    int ok = ctx &&
        EVP_DecryptInit_ex(ctx, EVP_aes_256_gcm(), NULL, key, record) == 1 &&
        EVP_DecryptUpdate(ctx, NULL, &written, aad, aad_size) == 1 &&
        EVP_DecryptUpdate(ctx, output, &written, ciphertext, length) == 1 &&
        EVP_CIPHER_CTX_ctrl(ctx, EVP_CTRL_GCM_SET_TAG, TAG_SIZE, (void *)(ciphertext + length)) == 1 &&
        EVP_DecryptFinal_ex(ctx, output + written, &tail) == 1 && written + tail == length;
    EVP_CIPHER_CTX_free(ctx);
    return ok;
#endif
}

static PyObject *read_record(PyObject *self, PyObject *args) {
    const unsigned char *record;
    const char *entry;
    Py_ssize_t size, entry_size;
    unsigned char key[KEY_SIZE] = {0};
    unsigned char label[17];
    int index;
    int ok;
    PyObject *output;
    (void)self;
    if (!PyArg_ParseTuple(args, "y#s#", &record, &size, &entry, &entry_size)) return NULL;
    index = entry_size == 5 && memcmp(entry, "index", 5) == 0;
    if (size > INT_MAX || size < GCM_OVERHEAD ||
        (!index && (entry_size != 16 || size < WRAPPED_KEY_SIZE + GCM_OVERHEAD))) {
        PyErr_SetString(PyExc_ValueError, "Invalid asset pack record");
        return NULL;
    }
    if (!index) {
        label[0] = 'w';
        memcpy(label + 1, entry, 16);
        if (!decrypt(doku2d_pack_key, record, WRAPPED_KEY_SIZE, label, sizeof(label), key)) {
            wipe(key, sizeof(key));
            PyErr_SetString(PyExc_ValueError, "Asset pack authentication failed");
            return NULL;
        }
        record += WRAPPED_KEY_SIZE;
        size -= WRAPPED_KEY_SIZE;
        label[0] = 'd';
    }
    output = PyBytes_FromStringAndSize(NULL, size - GCM_OVERHEAD);
    if (!output) {
        wipe(key, sizeof(key));
        return NULL;
    }
    ok = decrypt(index ? doku2d_pack_key : key, record, (int)size,
                 index ? (const unsigned char *)"index" : label,
                 index ? 5 : (int)sizeof(label), (unsigned char *)PyBytes_AS_STRING(output));
    wipe(key, sizeof(key));
    if (!ok) {
        wipe((unsigned char *)PyBytes_AS_STRING(output), (size_t)(size - GCM_OVERHEAD));
        Py_DECREF(output);
        PyErr_SetString(PyExc_ValueError, "Asset pack authentication failed");
        return NULL;
    }
    return output;
}

static PyMethodDef methods[] = {
    {"read_record", read_record, METH_VARARGS, "Authenticate and decrypt one asset record."},
    {NULL, NULL, 0, NULL}
};
static struct PyModuleDef module = {
    PyModuleDef_HEAD_INIT, "_doku2d_assets", NULL, -1, methods
};
PyMODINIT_FUNC PyInit__doku2d_assets(void) {
    return PyModule_Create(&module);
}
